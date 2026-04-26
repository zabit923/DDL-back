from enum import Enum


class AccountRole(str, Enum):
    user = "user"
    organizer = "organizer"
    admin = "admin"


class TournamentStatus(str, Enum):
    upcoming = "upcoming"
    live = "live"
    finished = "finished"


class BoFormat(str, Enum):
    BO1 = "BO1"
    BO3 = "BO3"
    BO5 = "BO5"


class SlotState(str, Enum):
    empty = "empty"
    pending_members = "pending_members"
    pending_admin = "pending_admin"
    approved = "approved"
    live = "live"
    finished = "finished"


class ApplicationStatus(str, Enum):
    draft = "draft"
    pending_members = "pending_members"
    pending_admin = "pending_admin"
    approved = "approved"
    rejected = "rejected"


class TeamMemberStatus(str, Enum):
    captain = "captain"
    active = "active"
    invited = "invited"


class TeamInviteStatus(str, Enum):
    pending = "pending"
    accepted = "accepted"
    declined = "declined"


class MatchStatus(str, Enum):
    scheduled = "scheduled"
    live = "live"
    finished = "finished"


class TournamentLinkKind(str, Enum):
    link = "link"
    stream = "stream"
