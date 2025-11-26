/**
 * TypeScript type definitions for the application.
 */

export interface User {
    id: number;
    email: string;
    full_name: string;
    role: "admin" | "librarian" | "member";
    status: "active" | "inactive";
    created_at: string;
}

export interface UserDetail extends User {
    updated_at: string;
    profile?: MemberProfile;
}

export interface MemberProfile {
    id: number;
    user_id: number;
    phone?: string;
    address?: string;
    date_of_birth?: string;
    membership_date: string;
    profile_picture_url?: string;
    created_at: string;
    updated_at: string;
}

export interface AuthResponse {
    access_token: string;
    refresh_token?: string;
    token_type: string;
    user: User;
}

export interface Book {
    id: number;
    isbn?: string;
    title: string;
    description?: string;
    publisher?: string;
    publication_year?: number;
    language: string;
    page_count?: number;
    cover_image_url?: string;
    created_at: string;
    updated_at: string;
}

export interface BookDetail extends Book {
    authors: Author[];
    genres: Genre[];
    copies: BookCopy[];
    available_copies_count: number;
    total_copies_count: number;
}

export interface Author {
    id: number;
    name: string;
    biography?: string;
    birth_year?: number;
    country?: string;
    created_at: string;
}

export interface Genre {
    id: number;
    name: string;
    description?: string;
    created_at: string;
}

export interface BookCopy {
    id: number;
    book_id: number;
    copy_number: string;
    condition: "excellent" | "good" | "fair" | "poor" | "damaged";
    status: "available" | "borrowed" | "reserved" | "maintenance" | "lost";
    location?: string;
    acquisition_date?: string;
    created_at: string;
    updated_at: string;
}

export interface Loan {
    id: number;
    user_id: number;
    user_name: string;
    user_email: string;
    copy_id: number;
    book_id: number;
    book_title: string;
    book_isbn?: string;
    copy_number: string;
    checkout_date: string;
    due_date: string;
    return_date?: string;
    renewal_count: number;
    status: "active" | "returned" | "overdue";
    checked_out_by?: number;
    checked_out_by_name?: string;
    returned_to?: number;
    returned_to_name?: string;
    is_overdue: boolean;
    days_overdue: number;
    fine_amount: number;
    created_at: string;
    updated_at: string;
}

export interface Reservation {
    id: number;
    user_id: number;
    user_name: string;
    user_email: string;
    book_id: number;
    book_title: string;
    book_isbn?: string;
    reservation_date: string;
    status: "active" | "fulfilled" | "cancelled" | "expired";
    expiry_date?: string;
    notified: boolean;
    fulfilled_date?: string;
    queue_position?: number;
    created_at: string;
    updated_at: string;
}

export interface Fine {
    id: number;
    user_id: number;
    user_name: string;
    user_email: string;
    loan_id?: number;
    book_title?: string;
    copy_number?: string;
    amount: number;
    reason: string;
    status: "unpaid" | "paid" | "waived";
    issued_date: string;
    paid_date?: string;
    waived_by?: number;
    waived_by_name?: string;
    created_at: string;
    updated_at: string;
}

export interface DashboardStats {
    // Member stats
    active_loans?: number;
    overdue_loans?: number;
    total_borrowed?: number;
    unpaid_fines?: number;
    active_reservations?: number;

    // Librarian/Admin stats
    total_books?: number;
    total_copies?: number;
    available_copies?: number;
    total_members?: number;
    active_members?: number;
    total_loans_today?: number;
    total_returns_today?: number;
    overdue_items?: number;
    pending_reservations?: number;
    total_fines_collected?: number;
}

export interface TrendingBook {
    book_id: number;
    title: string;
    isbn?: string;
    cover_image_url?: string;
    authors: string[];
    genres: string[];
    borrow_count: number;
    popularity_score: number;
}

export interface RecommendedBook {
    book_id: number;
    title: string;
    isbn?: string;
    cover_image_url?: string;
    authors: string[];
    genres: string[];
    recommendation_score: number;
    reason: string;
}

export interface PaginatedResponse<T> {
    items?: T[];
    books?: T[];
    users?: T[];
    loans?: T[];
    reservations?: T[];
    fines?: T[];
    total: number;
    page: number;
    page_size: number;
}
