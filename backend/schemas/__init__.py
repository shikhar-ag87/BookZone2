"""
Schemas package initialization.
Exports all schema classes for easy importing.
"""
from .user import (
    UserRole,
    UserStatus,
    UserRegisterRequest,
    UserLoginRequest,
    UserCreateRequest,
    UserUpdateRoleRequest,
    UserUpdateStatusRequest,
    UserProfileUpdateRequest,
    MemberProfileCreate,
    MemberProfileResponse,
    UserResponse,
    UserDetailResponse,
    AuthTokenResponse,
    UserListResponse,
    GenrePreferenceResponse,
    GenrePreferenceUpdateRequest,
)

from .book import (
    CopyCondition,
    CopyStatus,
    GenreCreate,
    AuthorCreate,
    BookCreateRequest,
    BookUpdateRequest,
    BookSearchRequest,
    BookCopyCreateRequest,
    BookCopyUpdateRequest,
    GenreResponse,
    AuthorResponse,
    BookCopyResponse,
    BookResponse,
    BookDetailResponse,
    BookListResponse,
    BookSearchResult,
)

from .loan import (
    LoanStatus,
    LoanCreateRequest,
    LoanReturnRequest,
    LoanRenewRequest,
    LoanResponse,
    LoanDetailResponse,
    LoanListResponse,
)

from .reservation import (
    ReservationStatus,
    ReservationCreateRequest,
    ReservationCancelRequest,
    ReservationFulfillRequest,
    ReservationResponse,
    ReservationDetailResponse,
    ReservationListResponse,
)

from .fine import (
    FineStatus,
    FineMarkPaidRequest,
    FineWaiveRequest,
    FineResponse,
    FineDetailResponse,
    FineSummaryResponse,
    FineListResponse,
)

from .analytics import (
    TrendingBookResponse,
    RecommendedBookResponse,
    DashboardStatsResponse,
    GenrePreferenceRequest,
    UserActivityResponse,
    SystemSettingResponse,
    SystemSettingUpdateRequest,
)

__all__ = [
    # User schemas
    "UserRole",
    "UserStatus",
    "UserRegisterRequest",
    "UserLoginRequest",
    "UserCreateRequest",
    "UserUpdateRoleRequest",
    "UserUpdateStatusRequest",
    "UserProfileUpdateRequest",
    "MemberProfileCreate",
    "MemberProfileResponse",
    "UserResponse",
    "UserDetailResponse",
    "AuthTokenResponse",
    "UserListResponse",
    # Book schemas
    "CopyCondition",
    "CopyStatus",
    "GenreCreate",
    "AuthorCreate",
    "BookCreateRequest",
    "BookUpdateRequest",
    "BookSearchRequest",
    "BookCopyCreateRequest",
    "BookCopyUpdateRequest",
    "GenreResponse",
    "AuthorResponse",
    "BookCopyResponse",
    "BookResponse",
    "BookDetailResponse",
    "BookListResponse",
    "BookSearchResult",
    # Loan schemas
    "LoanStatus",
    "LoanCreateRequest",
    "LoanReturnRequest",
    "LoanRenewRequest",
    "LoanResponse",
    "LoanDetailResponse",
    "LoanListResponse",
    # Reservation schemas
    "ReservationStatus",
    "ReservationCreateRequest",
    "ReservationCancelRequest",
    "ReservationFulfillRequest",
    "ReservationResponse",
    "ReservationDetailResponse",
    "ReservationListResponse",
    # Fine schemas
    "FineStatus",
    "FineMarkPaidRequest",
    "FineWaiveRequest",
    "FineResponse",
    "FineDetailResponse",
    "FineSummaryResponse",
    "FineListResponse",
    # Analytics schemas
    "TrendingBookResponse",
    "RecommendedBookResponse",
    "DashboardStatsResponse",
    "GenrePreferenceRequest",
    "UserActivityResponse",
    "SystemSettingResponse",
    "SystemSettingUpdateRequest",
]
