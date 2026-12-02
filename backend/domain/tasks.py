from core.errors import DomainError
from domain.compare import run as compare


def run(conn,kind,payload):
    if kind!="rank-contours":
        raise DomainError(400,"Unsupported contour operation")
    return compare(conn,payload["search_id"])
