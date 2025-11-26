-- ============================================================
-- User Mock Data - Simulating Active Library Usage
-- ============================================================
-- This adds 3 active members with various loans, reservations, 
-- fines, and genre preferences to simulate real usage
-- ============================================================

-- Add 3 member users
INSERT INTO users (email, password_hash, full_name, role, status, created_at) VALUES
('alice.wonder@email.com', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewY5GyYfqK7u.S8W', 'Alice Wonderland', 'member', 'active', '2024-08-15 10:30:00'),
('bob.reader@email.com', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewY5GyYfqK7u.S8W', 'Bob Reader', 'member', 'active', '2024-09-20 14:15:00'),
('carol.bookworm@email.com', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewY5GyYfqK7u.S8W', 'Carol Bookworm', 'member', 'active', '2024-10-05 09:45:00');

-- Add member profiles with complete information
INSERT INTO member_profiles (user_id, phone, address, date_of_birth, membership_date, profile_picture_url) VALUES
((SELECT id FROM users WHERE email = 'alice.wonder@email.com'), '+1-555-0101', '123 Fantasy Lane, Wonderland, WL 12345', '1995-03-15', '2024-08-15', 'https://i.pravatar.cc/150?img=5'),
((SELECT id FROM users WHERE email = 'bob.reader@email.com'), '+1-555-0102', '456 Book Street, Reading, RD 67890', '1988-07-22', '2024-09-20', 'https://i.pravatar.cc/150?img=12'),
((SELECT id FROM users WHERE email = 'carol.bookworm@email.com'), '+1-555-0103', '789 Library Avenue, Bookville, BV 11223', '1992-11-08', '2024-10-05', 'https://i.pravatar.cc/150?img=9');

-- Add genre preferences for each user
-- Alice loves Fiction, Fantasy, and Sci-Fi
INSERT INTO user_genre_preferences (user_id, genre_id, preference_score) 
SELECT 
    (SELECT id FROM users WHERE email = 'alice.wonder@email.com'),
    id,
    CASE name
        WHEN 'Fiction' THEN 9
        WHEN 'Fantasy' THEN 10
        WHEN 'Science Fiction' THEN 8
        WHEN 'Mystery' THEN 6
    END
FROM genres 
WHERE name IN ('Fiction', 'Fantasy', 'Science Fiction', 'Mystery');

-- Bob prefers Non-Fiction, History, and Biography
INSERT INTO user_genre_preferences (user_id, genre_id, preference_score) 
SELECT 
    (SELECT id FROM users WHERE email = 'bob.reader@email.com'),
    id,
    CASE name
        WHEN 'History' THEN 9
        WHEN 'Biography' THEN 8
        WHEN 'Science' THEN 7
        WHEN 'Philosophy' THEN 6
    END
FROM genres 
WHERE name IN ('History', 'Biography', 'Science', 'Philosophy');

-- Carol enjoys Romance, Literary Fiction, and Contemporary
INSERT INTO user_genre_preferences (user_id, genre_id, preference_score) 
SELECT 
    (SELECT id FROM users WHERE email = 'carol.bookworm@email.com'),
    id,
    CASE name
        WHEN 'Fiction' THEN 8
        WHEN 'Romance' THEN 10
        WHEN 'Classic' THEN 9
        WHEN 'Drama' THEN 7
    END
FROM genres 
WHERE name IN ('Fiction', 'Romance', 'Classic', 'Drama');

-- ============================================================
-- ACTIVE LOANS
-- ============================================================

-- Alice has 2 active loans
INSERT INTO loans (user_id, copy_id, checkout_date, due_date, status, renewal_count, checked_out_by) VALUES
-- Currently reading "Norwegian Wood"
((SELECT id FROM users WHERE email = 'alice.wonder@email.com'), 
 (SELECT id FROM book_copies WHERE copy_number = 'B001-C001' LIMIT 1),
 CURRENT_DATE - INTERVAL '5 days',
 CURRENT_DATE + INTERVAL '9 days',
 'active', 0,
 (SELECT id FROM users WHERE role = 'librarian' LIMIT 1)),

-- Currently reading "One Hundred Years of Solitude"
((SELECT id FROM users WHERE email = 'alice.wonder@email.com'),
 (SELECT id FROM book_copies WHERE copy_number = 'B002-C001' LIMIT 1),
 CURRENT_DATE - INTERVAL '7 days',
 CURRENT_DATE + INTERVAL '7 days',
 'active', 0,
 (SELECT id FROM users WHERE role = 'librarian' LIMIT 1));

-- Bob has 1 active loan (renewed once)
INSERT INTO loans (user_id, copy_id, checkout_date, due_date, status, renewal_count, checked_out_by) VALUES
((SELECT id FROM users WHERE email = 'bob.reader@email.com'),
 (SELECT id FROM book_copies WHERE copy_number = 'B015-C001' LIMIT 1),
 CURRENT_DATE - INTERVAL '20 days',
 CURRENT_DATE + INTERVAL '8 days',
 'active', 1,
 (SELECT id FROM users WHERE role = 'librarian' LIMIT 1));

-- Carol has 3 active loans
INSERT INTO loans (user_id, copy_id, checkout_date, due_date, status, renewal_count, checked_out_by) VALUES
((SELECT id FROM users WHERE email = 'carol.bookworm@email.com'),
 (SELECT id FROM book_copies WHERE copy_number = 'B010-C001' LIMIT 1),
 CURRENT_DATE - INTERVAL '3 days',
 CURRENT_DATE + INTERVAL '11 days',
 'active', 0,
 (SELECT id FROM users WHERE role = 'librarian' LIMIT 1)),

((SELECT id FROM users WHERE email = 'carol.bookworm@email.com'),
 (SELECT id FROM book_copies WHERE copy_number = 'B025-C001' LIMIT 1),
 CURRENT_DATE - INTERVAL '6 days',
 CURRENT_DATE + INTERVAL '8 days',
 'active', 0,
 (SELECT id FROM users WHERE role = 'librarian' LIMIT 1)),

((SELECT id FROM users WHERE email = 'carol.bookworm@email.com'),
 (SELECT id FROM book_copies WHERE copy_number = 'B030-C001' LIMIT 1),
 CURRENT_DATE - INTERVAL '10 days',
 CURRENT_DATE + INTERVAL '4 days',
 'active', 0,
 (SELECT id FROM users WHERE role = 'librarian' LIMIT 1));

-- Update book copy statuses to borrowed
UPDATE book_copies SET status = 'borrowed' WHERE copy_number IN (
    'B001-C001', 'B002-C001', 'B015-C001', 'B010-C001', 'B025-C001', 'B030-C001'
);

-- ============================================================
-- RETURNED LOANS (LOAN HISTORY)
-- ============================================================

-- Alice's past loans (all returned on time)
INSERT INTO loans (user_id, copy_id, checkout_date, due_date, return_date, status, renewal_count, checked_out_by, returned_to) VALUES
((SELECT id FROM users WHERE email = 'alice.wonder@email.com'),
 (SELECT id FROM book_copies WHERE copy_number = 'B003-C001' LIMIT 1),
 CURRENT_DATE - INTERVAL '45 days',
 CURRENT_DATE - INTERVAL '31 days',
 CURRENT_DATE - INTERVAL '32 days',
 'returned', 0,
 (SELECT id FROM users WHERE role = 'librarian' LIMIT 1),
 (SELECT id FROM users WHERE role = 'librarian' LIMIT 1)),

((SELECT id FROM users WHERE email = 'alice.wonder@email.com'),
 (SELECT id FROM book_copies WHERE copy_number = 'B005-C001' LIMIT 1),
 CURRENT_DATE - INTERVAL '60 days',
 CURRENT_DATE - INTERVAL '46 days',
 CURRENT_DATE - INTERVAL '47 days',
 'returned', 1,
 (SELECT id FROM users WHERE role = 'librarian' LIMIT 1),
 (SELECT id FROM users WHERE role = 'librarian' LIMIT 1));

-- Bob's past loans (one was overdue)
INSERT INTO loans (user_id, copy_id, checkout_date, due_date, return_date, status, renewal_count, checked_out_by, returned_to) VALUES
((SELECT id FROM users WHERE email = 'bob.reader@email.com'),
 (SELECT id FROM book_copies WHERE copy_number = 'B020-C001' LIMIT 1),
 CURRENT_DATE - INTERVAL '35 days',
 CURRENT_DATE - INTERVAL '21 days',
 CURRENT_DATE - INTERVAL '16 days',
 'returned', 0,
 (SELECT id FROM users WHERE role = 'librarian' LIMIT 1),
 (SELECT id FROM users WHERE role = 'librarian' LIMIT 1));

-- Carol's past loans
INSERT INTO loans (user_id, copy_id, checkout_date, due_date, return_date, status, renewal_count, checked_out_by, returned_to) VALUES
((SELECT id FROM users WHERE email = 'carol.bookworm@email.com'),
 (SELECT id FROM book_copies WHERE copy_number = 'B012-C001' LIMIT 1),
 CURRENT_DATE - INTERVAL '50 days',
 CURRENT_DATE - INTERVAL '36 days',
 CURRENT_DATE - INTERVAL '38 days',
 'returned', 0,
 (SELECT id FROM users WHERE role = 'librarian' LIMIT 1),
 (SELECT id FROM users WHERE role = 'librarian' LIMIT 1)),

((SELECT id FROM users WHERE email = 'carol.bookworm@email.com'),
 (SELECT id FROM book_copies WHERE copy_number = 'B018-C001' LIMIT 1),
 CURRENT_DATE - INTERVAL '70 days',
 CURRENT_DATE - INTERVAL '56 days',
 CURRENT_DATE - INTERVAL '55 days',
 'returned', 0,
 (SELECT id FROM users WHERE role = 'librarian' LIMIT 1),
 (SELECT id FROM users WHERE role = 'librarian' LIMIT 1));

-- ============================================================
-- FINES
-- ============================================================

-- Bob has an overdue fine (5 days late = $2.50)
INSERT INTO fines (user_id, loan_id, amount, reason, status, issued_date) VALUES
((SELECT id FROM users WHERE email = 'bob.reader@email.com'),
 (SELECT id FROM loans WHERE user_id = (SELECT id FROM users WHERE email = 'bob.reader@email.com') 
  AND copy_id = (SELECT id FROM book_copies WHERE copy_number = 'B020-C001' LIMIT 1) LIMIT 1),
 2.50,
 'Late return: 5 days overdue',
 'unpaid',
 CURRENT_DATE - INTERVAL '16 days');

-- Carol has a paid fine from previous overdue
INSERT INTO fines (user_id, loan_id, amount, reason, status, issued_date, paid_date) VALUES
((SELECT id FROM users WHERE email = 'carol.bookworm@email.com'),
 (SELECT id FROM loans WHERE user_id = (SELECT id FROM users WHERE email = 'carol.bookworm@email.com')
  AND copy_id = (SELECT id FROM book_copies WHERE copy_number = 'B012-C001' LIMIT 1) LIMIT 1),
 1.00,
 'Late return: 2 days overdue',
 'paid',
 CURRENT_DATE - INTERVAL '38 days',
 CURRENT_DATE - INTERVAL '30 days');

-- ============================================================
-- RESERVATIONS
-- ============================================================

-- Alice has an active reservation for a popular book (all copies borrowed)
INSERT INTO reservations (user_id, book_id, reservation_date, status, expiry_date) VALUES
((SELECT id FROM users WHERE email = 'alice.wonder@email.com'),
 (SELECT id FROM books WHERE isbn = '9780143125969' LIMIT 1), -- The Three-Body Problem
 CURRENT_DATE - INTERVAL '2 days',
 'active',
 CURRENT_DATE + INTERVAL '12 days');

-- Bob has an active reservation
INSERT INTO reservations (user_id, book_id, reservation_date, status, expiry_date) VALUES
((SELECT id FROM users WHERE email = 'bob.reader@email.com'),
 (SELECT id FROM books WHERE isbn = '9780143058144' LIMIT 1), -- Crime and Punishment
 CURRENT_DATE - INTERVAL '1 day',
 'active',
 CURRENT_DATE + INTERVAL '13 days');

-- Carol has a fulfilled reservation (ready for pickup)
INSERT INTO reservations (user_id, book_id, reservation_date, status, fulfilled_date, notified) VALUES
((SELECT id FROM users WHERE email = 'carol.bookworm@email.com'),
 (SELECT id FROM books WHERE isbn = '9780141439518' LIMIT 1), -- Pride and Prejudice
 CURRENT_DATE - INTERVAL '5 days',
 'fulfilled',
 CURRENT_DATE - INTERVAL '1 day',
 true);

-- Alice has a cancelled reservation (she found it elsewhere)
INSERT INTO reservations (user_id, book_id, reservation_date, status) VALUES
((SELECT id FROM users WHERE email = 'alice.wonder@email.com'),
 (SELECT id FROM books WHERE isbn = '9780452284234' LIMIT 1), -- The Handmaid's Tale
 CURRENT_DATE - INTERVAL '10 days',
 'cancelled');

-- ============================================================
-- Summary of User Activity
-- ============================================================
-- Alice: 2 active loans, 1 active reservation, 1 cancelled reservation, 2 returned loans, no fines
-- Bob: 1 active loan (renewed), 1 active reservation, 1 returned loan (overdue), 1 unpaid fine ($2.50)
-- Carol: 3 active loans, 1 fulfilled reservation, 2 returned loans (1 overdue), 1 paid fine ($1.00)
