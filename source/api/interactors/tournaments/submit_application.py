from fastapi import HTTPException, status

from source.api.dependency.tournaments.gateway import TournamentGateway
from source.api.dependency.tournaments.reader import TournamentReader
from source.common.commiter import Commiter
from source.db.models.application import Application
from source.db.models.choises.enum import ApplicationStatus, SlotState, TeamMemberStatus, TournamentStatus
from source.db.models.notification import Notification
from source.db.models.user import User
from source.schemas.pydantic.tournaments import ApplicationDTO, CreateApplicationRequest
from source.services.serializers import serialize_application


class SubmitApplicationInteractor:
    def __init__(
        self,
        reader: TournamentReader,
        gateway: TournamentGateway,
        commiter: Commiter,
    ):
        self._reader = reader
        self._gateway = gateway
        self._commiter = commiter

    async def submit(self, slug: str, payload: CreateApplicationRequest, user: User) -> ApplicationDTO:
        tournament = await self._reader.get_by_slug(slug)
        if not tournament:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Tournament not found")
        if tournament.status != TournamentStatus.upcoming or not tournament.can_apply:
            raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Tournament does not accept applications")

        team = await self._reader.get_team(payload.team_id)
        if not team:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Team not found")
        if team.captain_id != user.id:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Only team captain can submit application")

        members = list(team.members)
        if len(members) != 6:
            raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Team must contain 6 players")
        if not any(member.status == TeamMemberStatus.captain and member.user_id == user.id for member in members):
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="User is not team captain")
        if any(member.status == TeamMemberStatus.invited for member in members):
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="All invited players must accept invitation before application",
            )

        slot = await self._reader.get_slot(tournament_id=tournament.id, slot_no=payload.slot_no)
        if not slot or slot.state != SlotState.empty:
            raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Slot is unavailable")

        exists = await self._reader.get_existing_application(tournament_id=tournament.id, team_id=team.id)
        if exists:
            raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Team already has an application")

        application = await self._gateway.add_application(
            Application(
                tournament_id=tournament.id,
                team_id=team.id,
                slot_no=payload.slot_no,
                status=ApplicationStatus.pending_admin,
            )
        )

        for member in members:
            await self._gateway.add_notification(
                Notification(
                    recipient_id=member.user_id,
                    title="Application submitted",
                    body=f"{team.name} applied for slot {payload.slot_no}. Waiting for admin review.",
                    localized={
                        "ru": {
                            "title": "Zayavka otpravlena",
                            "body": f"{team.name} podala zayavku na slot {payload.slot_no}. Ozhidaetsya reshenie administratora.",
                        }
                    },
                    href=f"/tournaments/{tournament.slug}",
                )
            )

        await self._commiter.commit()
        created_tournament = await self._reader.get_by_id(tournament.id)
        created = next(item for item in created_tournament.applications if item.id == application.id)
        return serialize_application(created)
