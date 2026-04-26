from typing import AsyncIterable

from dishka import AsyncContainer, Provider, Scope, from_context, make_async_container, provide
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from source.api.dependency.admin.gateway import AdminGateway
from source.api.dependency.admin.gateway_impl import AdminGatewayImpl
from source.api.dependency.admin.reader import AdminReader
from source.api.dependency.admin.reader_impl import AdminReaderImpl
from source.api.dependency.auth.gateway import AuthGateway
from source.api.dependency.auth.gateway_impl import AuthGatewayImpl
from source.api.dependency.auth.reader import AuthReader
from source.api.dependency.auth.reader_impl import AuthReaderImpl
from source.api.dependency.news.reader import NewsReader
from source.api.dependency.news.reader_impl import NewsReaderImpl
from source.api.dependency.notifications.gateway import NotificationGateway
from source.api.dependency.notifications.gateway_impl import NotificationGatewayImpl
from source.api.dependency.notifications.reader import NotificationReader
from source.api.dependency.notifications.reader_impl import NotificationReaderImpl
from source.api.dependency.profile.reader import ProfileReader
from source.api.dependency.profile.reader_impl import ProfileReaderImpl
from source.api.dependency.teams.gateway import TeamGateway
from source.api.dependency.teams.gateway_impl import TeamGatewayImpl
from source.api.dependency.teams.reader import TeamReader
from source.api.dependency.teams.reader_impl import TeamReaderImpl
from source.api.dependency.tournaments.gateway import TournamentGateway
from source.api.dependency.tournaments.gateway_impl import TournamentGatewayImpl
from source.api.dependency.tournaments.reader import TournamentReader
from source.api.dependency.tournaments.reader_impl import TournamentReaderImpl
from source.api.dependency.users.gateway import UserGateway
from source.api.dependency.users.gateway_impl import UserGatewayImpl
from source.api.dependency.users.reader import UserReader
from source.api.dependency.users.reader_impl import UserReaderImpl
from source.api.interactors.admin.interactor import AdminInteractor
from source.api.interactors.auth.interactor import AuthInteractor
from source.api.interactors.notifications import NotificationInteractor
from source.api.interactors.teams.interactor import TeamInteractor
from source.api.interactors.tournaments.submit_application import SubmitApplicationInteractor
from source.api.interactors.users.interactor import UserInteractor
from source.api.queries.home.get import GetHomeQuery
from source.api.queries.news.get import GetNewsQuery
from source.api.queries.notifications.get import GetNotificationsQuery
from source.api.queries.profile.get import GetProfileQuery
from source.api.queries.tournaments.get import GetTournamentQuery
from source.api.queries.users.search import SearchUsersQuery
from source.common.commiter import Commiter
from source.config.settings import Settings, settings
from source.db import db_helper
from source.db.sa_commiter import SACommiter


class AppProvider(Provider):
    config = from_context(provides=Settings, scope=Scope.APP)

    sa_commiter = provide(SACommiter, scope=Scope.REQUEST, provides=Commiter)

    auth_reader = provide(AuthReaderImpl, scope=Scope.REQUEST, provides=AuthReader)
    auth_gateway = provide(AuthGatewayImpl, scope=Scope.REQUEST, provides=AuthGateway)
    auth_interactor = provide(AuthInteractor, scope=Scope.REQUEST)

    user_reader = provide(UserReaderImpl, scope=Scope.REQUEST, provides=UserReader)
    user_gateway = provide(UserGatewayImpl, scope=Scope.REQUEST, provides=UserGateway)
    user_interactor = provide(UserInteractor, scope=Scope.REQUEST)
    search_users_query = provide(SearchUsersQuery, scope=Scope.REQUEST)

    profile_reader = provide(ProfileReaderImpl, scope=Scope.REQUEST, provides=ProfileReader)
    get_profile_query = provide(GetProfileQuery, scope=Scope.REQUEST)

    team_reader = provide(TeamReaderImpl, scope=Scope.REQUEST, provides=TeamReader)
    team_gateway = provide(TeamGatewayImpl, scope=Scope.REQUEST, provides=TeamGateway)
    team_interactor = provide(TeamInteractor, scope=Scope.REQUEST)

    tournament_reader = provide(TournamentReaderImpl, scope=Scope.REQUEST, provides=TournamentReader)
    tournament_gateway = provide(TournamentGatewayImpl, scope=Scope.REQUEST, provides=TournamentGateway)
    get_tournament_query = provide(GetTournamentQuery, scope=Scope.REQUEST)
    submit_application_interactor = provide(SubmitApplicationInteractor, scope=Scope.REQUEST)

    news_reader = provide(NewsReaderImpl, scope=Scope.REQUEST, provides=NewsReader)
    get_news_query = provide(GetNewsQuery, scope=Scope.REQUEST)

    get_home_query = provide(GetHomeQuery, scope=Scope.REQUEST)

    notification_reader = provide(NotificationReaderImpl, scope=Scope.REQUEST, provides=NotificationReader)
    notification_gateway = provide(NotificationGatewayImpl, scope=Scope.REQUEST, provides=NotificationGateway)
    get_notifications_query = provide(GetNotificationsQuery, scope=Scope.REQUEST)
    notification_interactor = provide(NotificationInteractor, scope=Scope.REQUEST)

    admin_reader = provide(AdminReaderImpl, scope=Scope.REQUEST, provides=AdminReader)
    admin_gateway = provide(AdminGatewayImpl, scope=Scope.REQUEST, provides=AdminGateway)
    admin_interactor = provide(AdminInteractor, scope=Scope.REQUEST)


class SessionProvider(Provider):
    @provide(scope=Scope.APP)
    def provide_session_maker(self) -> async_sessionmaker[AsyncSession]:
        return db_helper.session_factory

    @provide(scope=Scope.REQUEST)
    async def provide_session(
        self,
        session_maker: async_sessionmaker[AsyncSession],
    ) -> AsyncIterable[AsyncSession]:
        async with session_maker() as session:
            yield session


def setup_di() -> AsyncContainer:
    return make_async_container(
        AppProvider(),
        SessionProvider(),
        context={Settings: settings},
    )
