from datetime import datetime, timezone
from uuid import UUID

from fastapi import HTTPException, UploadFile, status

from source.api.dependency.admin.gateway import AdminGateway
from source.api.dependency.admin.reader import AdminReader
from source.common.commiter import Commiter
from source.config.settings import Settings
from source.db.models.application import Application
from source.db.models.bracket import BracketSlot
from source.db.models.choises.enum import ApplicationStatus, SlotState
from source.db.models.match import Match
from source.db.models.news import News, NewsLocalization
from source.db.models.notification import Notification
from source.db.models.telegram_broadcast import TelegramBroadcast
from source.db.models.tournament import Tournament, TournamentLink, TournamentLocalization, TournamentRule
from source.schemas.pydantic.admin import (
    AdminApplicationActionRequest,
    AdminBracketSlotPayload,
    AdminImageUploadResponse,
    AdminMatchPayload,
    AdminNewsCreateRequest,
    AdminNewsUpdateRequest,
    AdminTournamentCreateRequest,
    AdminTournamentLinkPayload,
    AdminTournamentRulePayload,
    AdminTournamentUpdateRequest,
    AdminUserDTO,
)
from source.schemas.pydantic.news import NewsDTO
from source.schemas.pydantic.tournaments import ApplicationDTO, TournamentDetailDTO
from source.db.models.user import User
from source.services.serializers import serialize_application, serialize_news, serialize_tournament
from source.services.serializers import serialize_user
from source.services.telegram import build_tournament_announcement
from source.services.uploads import save_image_upload


class AdminInteractor:
    def __init__(
        self,
        reader: AdminReader,
        gateway: AdminGateway,
        commiter: Commiter,
        config: Settings,
    ):
        self._reader = reader
        self._gateway = gateway
        self._commiter = commiter
        self._config = config

    async def list_applications(self, status_filter: ApplicationStatus | None = None, query: str = "") -> list[ApplicationDTO]:
        applications = await self._reader.list_applications(status=status_filter, query=query)
        return [serialize_application(item) for item in applications]

    async def list_users(self, query: str = "", team_query: str = "", limit: int = 50) -> list[AdminUserDTO]:
        users = await self._reader.list_users(query=query, team_query=team_query, limit=limit)
        return [self._serialize_admin_user(item) for item in users]

    async def delete_user(self, user_id: UUID, current_user_id: UUID) -> None:
        if user_id == current_user_id:
            raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Cannot delete yourself")

        user = await self._reader.get_user(user_id)
        if not user:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")

        await self._gateway.delete_user(user)
        await self._commiter.commit()

    async def upload_image(self, file: UploadFile) -> AdminImageUploadResponse:
        image_url = await save_image_upload(
            file,
            directory=self._config.storage.image_storage_dir,
            public_storage_url=self._config.storage.public_storage_url,
            public_path="images",
            allowed_types=self._config.storage.allowed_image_types,
            max_size_bytes=self._config.storage.max_image_size_bytes,
        )
        return AdminImageUploadResponse(image_url=image_url)

    async def approve_application(self, application_id: UUID, payload: AdminApplicationActionRequest) -> ApplicationDTO:
        application = await self._get_application(application_id)
        slot = await self._reader.get_slot(tournament_id=application.tournament_id, slot_no=application.slot_no)
        if not slot:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Bracket slot not found")
        if slot.state != SlotState.empty:
            raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Slot is already occupied")

        application.status = ApplicationStatus.approved
        slot.state = SlotState.approved
        slot.team_id = application.team_id
        slot.application_id = application.id

        competing_applications = await self._reader.list_slot_applications(
            tournament_id=application.tournament_id,
            slot_no=application.slot_no,
        )
        for competing in competing_applications:
            if competing.id == application.id:
                continue
            if competing.status in (ApplicationStatus.approved, ApplicationStatus.rejected):
                continue
            competing.status = ApplicationStatus.rejected
            await self._notify_team(
                competing,
                title="Application rejected",
                body=f"{competing.team.name} was rejected for {competing.tournament.title}. Slot {competing.slot_no} is occupied.",
                ru_title="Zayavka otklonena",
                ru_body=f"{competing.team.name} otklonena dlya {competing.tournament.title}. Slot {competing.slot_no} uzhe zanyat.",
            )

        await self._notify_team(
            application,
            title="Application approved",
            body=f"{application.team.name} was approved for {application.tournament.title}.",
            ru_title="Zayavka odobrena",
            ru_body=f"{application.team.name} odobrena dlya {application.tournament.title}.",
        )
        await self._commiter.commit()
        return serialize_application(application)

    async def reject_application(self, application_id: UUID, payload: AdminApplicationActionRequest) -> ApplicationDTO:
        application = await self._get_application(application_id)
        application.status = ApplicationStatus.rejected
        slot = await self._reader.get_slot(tournament_id=application.tournament_id, slot_no=application.slot_no)
        if slot and slot.application_id == application.id:
            slot.state = SlotState.empty
            slot.team_id = None
            slot.application_id = None
            slot.score = None

        reason = f" Reason: {payload.reason}" if payload.reason else ""
        await self._notify_team(
            application,
            title="Application rejected",
            body=f"{application.team.name} was rejected for {application.tournament.title}.{reason}",
            ru_title="Zayavka otklonena",
            ru_body=f"{application.team.name} otklonena dlya {application.tournament.title}.{reason}",
        )
        await self._commiter.commit()
        return serialize_application(application)

    async def create_news(self, payload: AdminNewsCreateRequest) -> NewsDTO:
        news = News(
            slug=payload.slug.strip(),
            title=payload.title,
            teaser=payload.teaser,
            body=payload.body,
            image_url=payload.image_url,
            published_at=payload.published_at or datetime.now(timezone.utc),
        )
        self._set_news_localizations(news, payload.localized)
        news = await self._gateway.add_news(news)
        await self._notify_all_users_about_news(news)
        await self._commiter.commit()
        return serialize_news(news)

    async def update_news(self, news_id: UUID, payload: AdminNewsUpdateRequest) -> NewsDTO:
        news = await self._reader.get_news(news_id)
        if not news:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="News not found")

        update_data = payload.model_dump(exclude_unset=True)
        for field in ("slug", "title", "teaser", "body", "image_url", "published_at"):
            if field in update_data:
                setattr(news, field, update_data[field])
        if "localized" in update_data:
            self._set_news_localizations(news, payload.localized)

        await self._commiter.commit()
        return serialize_news(news)

    async def delete_news(self, news_id: UUID) -> None:
        news = await self._reader.get_news(news_id)
        if not news:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="News not found")
        await self._gateway.delete_news(news)
        await self._commiter.commit()

    async def create_tournament(self, payload: AdminTournamentCreateRequest) -> TournamentDetailDTO:
        tournament = Tournament(
            slug=payload.slug.strip(),
            title=payload.title,
            status=payload.status,
            bo_format=payload.bo_format,
            starts_at=payload.starts_at,
            prize_pool=payload.prize_pool,
            image_url=payload.image_url,
            max_teams_count=payload.max_teams_count,
            description=payload.description,
            can_apply=payload.can_apply,
            winner_team=payload.winner_team,
            final_score=payload.final_score,
        )
        self._set_tournament_children(
            tournament=tournament,
            localized=payload.localized,
            links=payload.links,
            rules=payload.rules,
            bracket=payload.bracket,
            matches=payload.matches,
        )
        tournament = await self._gateway.add_tournament(tournament)
        await self._notify_all_users_about_tournament(tournament)
        await self._create_tournament_broadcast(tournament)
        await self._commiter.commit()
        return serialize_tournament(tournament)

    async def update_tournament(self, tournament_id: UUID, payload: AdminTournamentUpdateRequest) -> TournamentDetailDTO:
        tournament = await self._reader.get_tournament(tournament_id)
        if not tournament:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Tournament not found")

        update_data = payload.model_dump(exclude_unset=True)
        for field in (
            "slug",
            "title",
            "status",
            "bo_format",
            "starts_at",
            "prize_pool",
            "image_url",
            "max_teams_count",
            "description",
            "can_apply",
            "winner_team",
            "final_score",
        ):
            if field in update_data:
                setattr(tournament, field, update_data[field])

        if any(field in update_data for field in ("localized", "links", "rules", "bracket", "matches")):
            self._set_tournament_children(
                tournament=tournament,
                localized=payload.localized if "localized" in update_data else None,
                links=payload.links if "links" in update_data else None,
                rules=payload.rules if "rules" in update_data else None,
                bracket=payload.bracket if "bracket" in update_data else None,
                matches=payload.matches if "matches" in update_data else None,
                replace_only_present=True,
            )

        await self._commiter.commit()
        return serialize_tournament(tournament)

    async def delete_tournament(self, tournament_id: UUID) -> None:
        tournament = await self._reader.get_tournament(tournament_id)
        if not tournament:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Tournament not found")
        await self._gateway.delete_tournament(tournament)
        await self._commiter.commit()

    async def _get_application(self, application_id: UUID) -> Application:
        application = await self._reader.get_application(application_id)
        if not application:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Application not found")
        return application

    async def _notify_team(
        self,
        application: Application,
        title: str,
        body: str,
        ru_title: str,
        ru_body: str,
    ) -> None:
        for member in application.team.members:
            await self._gateway.add_notification(
                Notification(
                    recipient_id=member.user_id,
                    title=title,
                    body=body,
                    localized={"ru": {"title": ru_title, "body": ru_body}},
                    href=f"/tournaments/{application.tournament.slug}",
                )
            )

    async def _create_tournament_broadcast(self, tournament: Tournament) -> None:
        await self._gateway.add_telegram_broadcast(
            TelegramBroadcast(
                title=f"New tournament: {tournament.title}",
                body=build_tournament_announcement(self._config, tournament),
            )
        )

    async def _notify_all_users_about_news(self, news: News) -> None:
        user_ids = await self._reader.list_user_ids()
        await self._gateway.add_notifications(
            [
                Notification(
                    recipient_id=user_id,
                    title="New news",
                    body=f"{news.title} is available now.",
                    localized={
                        "ru": {
                            "title": "Новая новость",
                            "body": f"Опубликована новость: {news.title}.",
                        }
                    },
                    href=f"/news/{news.slug}",
                )
                for user_id in user_ids
            ]
        )

    async def _notify_all_users_about_tournament(self, tournament: Tournament) -> None:
        user_ids = await self._reader.list_user_ids()
        await self._gateway.add_notifications(
            [
                Notification(
                    recipient_id=user_id,
                    title="New tournament",
                    body=f"{tournament.title} is available now.",
                    localized={
                        "ru": {
                            "title": "Новый турнир",
                            "body": f"Создан турнир: {tournament.title}.",
                        }
                    },
                    href=f"/tournaments/{tournament.slug}",
                )
                for user_id in user_ids
            ]
        )

    @staticmethod
    def _serialize_admin_user(user: User) -> AdminUserDTO:
        team_membership = user.team_memberships[0] if user.team_memberships else None
        team = team_membership.team if team_membership else None
        user_dto = serialize_user(user)
        return AdminUserDTO(
            **user_dto.model_dump(),
            team_id=team.id if team else None,
            team_name=team.name if team else None,
        )

    @staticmethod
    def _set_news_localizations(news: News, localized) -> None:
        existing_by_language = {item.language: item for item in news.localizations}
        next_localizations = []
        for language, item in (localized or {}).items():
            localization = existing_by_language.get(language) or NewsLocalization(language=language)
            localization.title = item.title
            localization.teaser = item.teaser
            localization.body = item.body
            next_localizations.append(localization)
        news.localizations = next_localizations

    @staticmethod
    def _set_tournament_children(
        tournament: Tournament,
        localized: dict | None = None,
        links: list[AdminTournamentLinkPayload] | None = None,
        rules: list[AdminTournamentRulePayload] | None = None,
        bracket: list[AdminBracketSlotPayload] | None = None,
        matches: list[AdminMatchPayload] | None = None,
        replace_only_present: bool = False,
    ) -> None:
        if localized is not None or not replace_only_present:
            existing_by_language = {item.language: item for item in tournament.localizations}
            next_localizations = []
            for language, item in (localized or {}).items():
                localization = existing_by_language.get(language) or TournamentLocalization(language=language)
                localization.title = item.title
                localization.description = item.description
                localization.prize_pool = item.prize_pool
                localization.links = item.links
                localization.rules = item.rules
                localization.matches = item.matches
                next_localizations.append(localization)
            tournament.localizations = next_localizations
        if links is not None or not replace_only_present:
            tournament.links = [
                TournamentLink(
                    label=item.label,
                    url=item.url,
                    kind=item.kind,
                    sort_order=item.sort_order,
                )
                for item in (links or [])
            ]
        if rules is not None or not replace_only_present:
            tournament.rules = [TournamentRule(body=item.body, sort_order=item.sort_order) for item in (rules or [])]
        if bracket is not None or not replace_only_present:
            tournament.bracket = [
                BracketSlot(
                    slot_no=item.slot_no,
                    seed=item.seed,
                    state=item.state,
                    team_id=item.team_id,
                    application_id=item.application_id,
                    score=item.score,
                )
                for item in (bracket or [])
            ]
        if matches is not None or not replace_only_present:
            tournament.matches = [
                Match(
                    title=item.title,
                    team_a_name=item.team_a,
                    team_b_name=item.team_b,
                    score=item.score,
                    starts_at=item.starts_at,
                    status=item.status,
                    stream_url=item.stream_url,
                )
                for item in (matches or [])
            ]
