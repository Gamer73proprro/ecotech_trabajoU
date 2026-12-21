class ServiceError(Exception):
    status_code = 400


class NotFoundError(ServiceError):
    status_code = 404


class ConflictError(ServiceError):
    status_code = 409


class ForbiddenError(ServiceError):
    status_code = 403


class InvalidOperationError(ServiceError):
    status_code = 422


class ExternalServiceError(ServiceError):
    status_code = 502
