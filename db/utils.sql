-- Users
SELECT * FROM users WHERE email = 'user@example.com';
SELECT * FROM users WHERE id = 1;
SELECT * FROM users WHERE auth_user_id = 'uuid-here';
SELECT * FROM users ORDER BY created_at DESC LIMIT 20 OFFSET 0;
SELECT * FROM users WHERE role = 'member';
SELECT * FROM users WHERE status = 'active';
SELECT COUNT(*) FROM users;
INSERT INTO users (auth_user_id, email, full_name, role, status, created_at, updated_at)
VALUES ('uuid', 'email@example.com', 'John Doe', 'member', 'active', NOW(), NOW()) RETURNING *;
UPDATE users SET full_name = 'New Name', updated_at = NOW() WHERE id = 1 RETURNING *;
UPDATE users SET role = 'librarian', updated_at = NOW() WHERE id = 1 RETURNING *;
UPDATE users SET status = 'inactive', updated_at = NOW() WHERE id = 1 RETURNING *;
DELETE FROM users WHERE id = 1 RETURNING *;

-- Member profiles
SELECT * FROM member_profiles WHERE user_id = 1;
INSERT INTO member_profiles (user_id, phone, address, date_of_birth, membership_date, created_at, updated_at)
VALUES (1,'123-456-7890','123 Main St','1990-01-01',CURRENT_DATE,NOW(),NOW()) RETURNING *;
UPDATE member_profiles SET phone='987-654-3210',address='456 Oak St',profile_picture_url='https://example.com/pic.jpg',updated_at=NOW()
WHERE user_id=1 RETURNING *;
SELECT u.*,mp.phone,mp.address,mp.date_of_birth,mp.membership_date,mp.profile_picture_url
FROM users u LEFT JOIN member_profiles mp ON u.id=mp.user_id WHERE u.id=1;

-- Books
SELECT * FROM books ORDER BY created_at DESC LIMIT 20 OFFSET 0;
SELECT * FROM books WHERE id = 1;
SELECT * FROM books WHERE isbn = '9780743273565';
SELECT * FROM books WHERE title ILIKE '%harry potter%';
SELECT * FROM books WHERE language = 'English';
SELECT * FROM books WHERE publication_year>=2000 AND publication_year<=2020;
SELECT COUNT(*) FROM books;
INSERT INTO books (isbn,title,description,publisher,publication_year,language,page_count,created_at,updated_at)
VALUES ('9780743273565','The Great Gatsby','A novel...','Scribner',1925,'English',180,NOW(),NOW()) RETURNING *;
UPDATE books SET title='Updated Title',description='New description',updated_at=NOW() WHERE id=1 RETURNING *;
DELETE FROM books WHERE id=1 RETURNING *;

-- Authors
SELECT * FROM authors ORDER BY name;
SELECT * FROM authors WHERE id = 1;
SELECT * FROM authors WHERE name ILIKE '%rowling%';
INSERT INTO authors (name,biography,birth_year,country,created_at)
VALUES ('J.K. Rowling','British author...',1965,'United Kingdom',NOW()) RETURNING *;
SELECT b.* FROM books b JOIN book_authors ba ON b.id=ba.book_id WHERE ba.author_id=1;
SELECT a.* FROM authors a JOIN book_authors ba ON a.id=ba.author_id WHERE ba.book_id=1;
INSERT INTO book_authors (book_id,author_id) VALUES (1,1);
DELETE FROM book_authors WHERE book_id=1 AND author_id=1;

-- Genres
SELECT * FROM genres ORDER BY name;
SELECT * FROM genres WHERE id = 1;
SELECT * FROM genres WHERE name='Fiction';
INSERT INTO genres (name,description,created_at)
VALUES ('Science Fiction','Futuristic and speculative fiction',NOW()) RETURNING *;
SELECT b.* FROM books b JOIN book_genres bg ON b.id=bg.book_id WHERE bg.genre_id=1;
SELECT g.* FROM genres g JOIN book_genres bg ON g.id=bg.genre_id WHERE bg.book_id=1;
INSERT INTO book_genres (book_id,genre_id) VALUES (1,1);
DELETE FROM book_genres WHERE book_id=1 AND genre_id=1;
SELECT g.name,COUNT(bg.book_id) AS book_count
FROM genres g LEFT JOIN book_genres bg ON g.id=bg.genre_id
GROUP BY g.id,g.name ORDER BY book_count DESC;

-- Copies
SELECT * FROM book_copies WHERE book_id=1;
SELECT * FROM book_copies WHERE id=1;
SELECT * FROM book_copies WHERE copy_number='B001-C001';
SELECT * FROM book_copies WHERE status='available';
SELECT * FROM book_copies WHERE book_id=1 AND status='available';
SELECT COUNT(*) FROM book_copies WHERE book_id=1 AND status='available';
INSERT INTO book_copies (book_id,copy_number,condition,status,location,acquisition_date,created_at,updated_at)
VALUES (1,'B001-C001','good','available','Shelf A-1',CURRENT_DATE,NOW(),NOW()) RETURNING *;
UPDATE book_copies SET status='borrowed',updated_at=NOW() WHERE id=1 RETURNING *;
UPDATE book_copies SET condition='fair',updated_at=NOW() WHERE id=1 RETURNING *;
DELETE FROM book_copies WHERE id=1 RETURNING *;
SELECT b.*,COUNT(CASE WHEN bc.status='available' THEN 1 END) AS available_copies_count,COUNT(bc.id) AS total_copies_count
FROM books b LEFT JOIN book_copies bc ON b.id=bc.book_id WHERE b.id=1 GROUP BY b.id;

-- Loans
SELECT * FROM loans WHERE status='active' ORDER BY checkout_date DESC;
SELECT * FROM loans WHERE user_id=1 ORDER BY checkout_date DESC;
SELECT * FROM loans WHERE id=1;
SELECT * FROM loans WHERE user_id=1 AND status='active';
SELECT * FROM loans WHERE status='active' AND due_date < CURRENT_DATE;
SELECT * FROM loans WHERE user_id=1 AND status='active' AND due_date < CURRENT_DATE;
SELECT COUNT(*) FROM loans WHERE user_id=1 AND status='active';
INSERT INTO loans (user_id,copy_id,checkout_date,due_date,status,checked_out_by,created_at,updated_at)
VALUES (1,1,CURRENT_DATE,CURRENT_DATE+INTERVAL '14 days','active',2,NOW(),NOW()) RETURNING *;
UPDATE loans SET return_date=CURRENT_DATE,status='returned',returned_to=2,updated_at=NOW() WHERE id=1 RETURNING *;
UPDATE loans SET due_date = due_date + INTERVAL '14 days', renewal_count = renewal_count + 1, updated_at = NOW()
WHERE id = 1 RETURNING *;
UPDATE loans SET status='overdue',updated_at=NOW() WHERE id=1 RETURNING *;
SELECT l.*,u.full_name AS user_name,u.email AS user_email,b.id AS book_id,b.title AS book_title,b.isbn AS book_isbn,
bc.copy_number,bc.condition,librarian.full_name AS checked_out_by_name
FROM loans l JOIN users u ON l.user_id=u.id
JOIN book_copies bc ON l.copy_id=bc.id
JOIN books b ON bc.book_id=b.id
LEFT JOIN users librarian ON l.checked_out_by=librarian.id
WHERE l.id=1;
SELECT * FROM loans ORDER BY checkout_date DESC LIMIT 20 OFFSET 0;
SELECT * FROM loans WHERE status='active' AND due_date=CURRENT_DATE;
SELECT * FROM loans WHERE status='active' AND due_date BETWEEN CURRENT_DATE AND CURRENT_DATE + INTERVAL '3 days';
SELECT * FROM loans WHERE user_id=1 AND status='returned' ORDER BY return_date DESC LIMIT 10;

-- Reservations
SELECT * FROM reservations WHERE status='active' ORDER BY reservation_date;
SELECT * FROM reservations WHERE user_id=1 ORDER BY reservation_date DESC;
SELECT * FROM reservations WHERE book_id=1 AND status='active' ORDER BY reservation_date;
SELECT * FROM reservations WHERE id=1;
SELECT * FROM reservations WHERE user_id=1 AND book_id=1 AND status='active';
SELECT COUNT(*) FROM reservations WHERE user_id=1 AND status='active';
INSERT INTO reservations (user_id,book_id,reservation_date,status,created_at,updated_at)
VALUES (1,1,NOW(),'active',NOW(),NOW()) RETURNING *;
UPDATE reservations SET status='cancelled',updated_at=NOW() WHERE id=1 RETURNING *;
UPDATE reservations SET status='fulfilled',fulfilled_date=NOW(),updated_at=NOW() WHERE id=1 RETURNING *;
UPDATE reservations SET notified=TRUE,updated_at=NOW() WHERE id=1 RETURNING *;
SELECT r.*,u.full_name AS user_name,u.email,b.title AS book_title,b.isbn
FROM reservations r JOIN users u ON r.user_id=u.id JOIN books b ON r.book_id=b.id WHERE r.id=1;
SELECT r1.id,r1.user_id,r1.book_id,COUNT(r2.id)+1 AS queue_position
FROM reservations r1 LEFT JOIN reservations r2 ON r1.book_id=r2.book_id AND r2.status='active'
AND r2.reservation_date < r1.reservation_date
WHERE r1.status='active'
GROUP BY r1.id,r1.user_id,r1.book_id;

-- Fines
SELECT * FROM fines ORDER BY issued_date DESC;
SELECT * FROM fines WHERE user_id=1 ORDER BY issued_date DESC;
SELECT * FROM fines WHERE user_id=1 AND status='unpaid';
SELECT * FROM fines WHERE id=1;
SELECT * FROM fines WHERE loan_id=1;
SELECT SUM(amount) FROM fines WHERE user_id=1 AND status='unpaid';
INSERT INTO fines (user_id,loan_id,amount,reason,status,issued_date,created_at,updated_at)
VALUES (1,1,7.50,'Overdue book return','unpaid',CURRENT_DATE,NOW(),NOW()) RETURNING *;
UPDATE fines SET status='paid',paid_date=CURRENT_DATE,updated_at=NOW() WHERE id=1 RETURNING *;
UPDATE fines SET status='waived',waived_by=2,updated_at=NOW() WHERE id=1 RETURNING *;
SELECT f.*,u.full_name AS user_name,u.email AS user_email,b.title AS book_title,
l.checkout_date,l.due_date,l.return_date
FROM fines f JOIN users u ON f.user_id=u.id
LEFT JOIN loans l ON f.loan_id=l.id
LEFT JOIN book_copies bc ON l.copy_id=bc.id
LEFT JOIN books b ON bc.book_id=b.id
WHERE f.id=1;
SELECT SUM(amount) FROM fines WHERE status='paid';
SELECT * FROM fines WHERE loan_id=1 AND status='unpaid';

-- Genre prefs
SELECT * FROM user_genre_preferences WHERE user_id=1 ORDER BY preference_score DESC;
SELECT ugp.*,g.name AS genre_name,g.description
FROM user_genre_preferences ugp JOIN genres g ON ugp.genre_id=g.id
WHERE ugp.user_id=1 ORDER BY ugp.preference_score DESC;
SELECT * FROM user_genre_preferences WHERE user_id=1 ORDER BY preference_score DESC LIMIT 3;
INSERT INTO user_genre_preferences (user_id,genre_id,preference_score)
VALUES (1,1,9)
ON CONFLICT (user_id,genre_id) DO UPDATE SET preference_score=EXCLUDED.preference_score;
DELETE FROM user_genre_preferences WHERE user_id=1;
INSERT INTO user_genre_preferences (user_id,genre_id,preference_score)
VALUES (1,1,9),(1,2,8),(1,3,7);

-- System settings
SELECT * FROM system_settings;
SELECT value FROM system_settings WHERE key='loan_period_days';
UPDATE system_settings SET value='21',updated_at=NOW() WHERE key='loan_period_days' RETURNING *;
SELECT key,value FROM system_settings WHERE key IN ('loan_period_days','fine_per_day','max_books_per_member');

-- Stats
SELECT COUNT(*) FROM loans WHERE user_id=1 AND status='active';
SELECT COUNT(*) FROM loans WHERE user_id=1 AND status='active' AND due_date<CURRENT_DATE;
SELECT COUNT(*) FROM loans WHERE user_id=1;
SELECT COALESCE(SUM(amount),0) FROM fines WHERE user_id=1 AND status='unpaid';
SELECT COUNT(*) FROM reservations WHERE user_id=1 AND status='active';
SELECT COUNT(*) FROM books;
SELECT COUNT(*) FROM book_copies;
SELECT COUNT(*) FROM book_copies WHERE status='available';
SELECT COUNT(*) FROM users WHERE role='member';
SELECT COUNT(*) FROM users WHERE role='member' AND status='active';
SELECT COUNT(*) FROM loans WHERE checkout_date=CURRENT_DATE;
SELECT COUNT(*) FROM loans WHERE return_date=CURRENT_DATE;
SELECT COUNT(*) FROM loans WHERE status='active' AND due_date<CURRENT_DATE;
SELECT COUNT(*) FROM reservations WHERE status='active';
SELECT COALESCE(SUM(amount),0) FROM fines WHERE status='paid';

-- Recommendations
SELECT b.id,b.title,b.isbn,b.cover_image_url,COUNT(l.id) AS borrow_count
FROM books b JOIN book_copies bc ON b.id=bc.book_id
JOIN loans l ON bc.id=l.copy_id
WHERE l.checkout_date>=CURRENT_DATE-INTERVAL '7 days'
GROUP BY b.id ORDER BY borrow_count DESC LIMIT 10;
SELECT DISTINCT bg.genre_id
FROM loans l JOIN book_copies bc ON l.copy_id=bc.id
JOIN book_genres bg ON bc.book_id=bg.book_id
WHERE l.user_id=1 ORDER BY bg.genre_id;
SELECT b.* FROM books b JOIN book_genres bg ON b.id=bg.book_id WHERE bg.genre_id=1 LIMIT 10;
SELECT b.* FROM books b WHERE b.id NOT IN (
    SELECT DISTINCT bc.book_id FROM loans l JOIN book_copies bc ON l.copy_id=bc.id WHERE l.user_id=1
);
SELECT DISTINCT b2.*
FROM books b1 JOIN book_genres bg1 ON b1.id=bg1.book_id
JOIN book_genres bg2 ON bg1.genre_id=bg2.genre_id
JOIN books b2 ON bg2.book_id=b2.id
WHERE b1.id=1 AND b2.id!=1 LIMIT 5;

-- Search
SELECT * FROM books WHERE to_tsvector('english',title) @@ to_tsquery('english','harry & potter');
SELECT * FROM books WHERE title % 'hary poter' ORDER BY similarity(title,'hary poter') DESC;
SELECT * FROM authors WHERE name % 'jk rowling' ORDER BY similarity(name,'jk rowling') DESC;
SELECT DISTINCT b.*
FROM books b LEFT JOIN book_authors ba ON b.id=ba.book_id
LEFT JOIN authors a ON ba.author_id=a.id
WHERE b.title ILIKE '%search%' OR a.name ILIKE '%search%';
SELECT b.* FROM books b
WHERE b.language='English'
AND b.publication_year>=2000 AND b.publication_year<=2020
AND EXISTS (SELECT 1 FROM book_genres bg WHERE bg.book_id=b.id AND bg.genre_id=1)
ORDER BY b.publication_year DESC;

-- Complex
SELECT b.*,json_agg(DISTINCT jsonb_build_object('id',a.id,'name',a.name)) AS authors,
json_agg(DISTINCT jsonb_build_object('id',g.id,'name',g.name)) AS genres,
COUNT(DISTINCT CASE WHEN bc.status='available' THEN bc.id END) AS available_copies,
COUNT(DISTINCT bc.id) AS total_copies
FROM books b
LEFT JOIN book_authors ba ON b.id=ba.book_id
LEFT JOIN authors a ON ba.author_id=a.id
LEFT JOIN book_genres bg ON b.id=bg.book_id
LEFT JOIN genres g ON bg.genre_id=g.id
LEFT JOIN book_copies bc ON b.id=bc.book_id
WHERE b.id=1 GROUP BY b.id;

SELECT u.id,u.full_name,u.email,COUNT(l.id) AS total_loans,
COUNT(CASE WHEN l.status='active' THEN 1 END) AS active_loans
FROM users u JOIN loans l ON u.id=l.user_id
WHERE u.role='member' GROUP BY u.id ORDER BY total_loans DESC LIMIT 10;

SELECT b.id,b.title,COUNT(l.id) AS borrow_count
FROM books b JOIN book_copies bc ON b.id=bc.book_id
JOIN loans l ON bc.id=l.copy_id
GROUP BY b.id ORDER BY borrow_count DESC LIMIT 10;

SELECT b.* FROM books b LEFT JOIN book_copies bc ON b.id=bc.book_id WHERE bc.id IS NULL;

SELECT DISTINCT u.id,u.full_name,u.email,COUNT(l.id) AS overdue_count
FROM users u JOIN loans l ON u.id=l.user_id
WHERE l.status='active' AND l.due_date<CURRENT_DATE
GROUP BY u.id ORDER BY overdue_count DESC;

SELECT b.* FROM books b
WHERE NOT EXISTS (SELECT 1 FROM book_copies bc WHERE bc.book_id=b.id AND bc.status='available')
AND EXISTS (SELECT 1 FROM book_copies bc WHERE bc.book_id=b.id);

SELECT AVG(return_date - checkout_date) FROM loans WHERE return_date IS NOT NULL;

SELECT DISTINCT b.*
FROM books b JOIN book_genres bg ON b.id=bg.book_id
JOIN user_genre_preferences ugp ON bg.genre_id=ugp.genre_id
WHERE ugp.user_id=1 AND ugp.preference_score>=7;

-- Maintenance
DELETE FROM book_copies WHERE book_id NOT IN (SELECT id FROM books);
UPDATE reservations SET status='expired',updated_at=NOW()
WHERE status='active' AND reservation_date < NOW() - INTERVAL '30 days' AND notified=FALSE;
UPDATE loans SET status='overdue',updated_at=NOW() WHERE status='active' AND due_date<CURRENT_DATE;
SELECT u.* FROM users u
WHERE u.role='member'
AND NOT EXISTS (SELECT 1 FROM loans WHERE user_id=u.id)
AND NOT EXISTS (SELECT 1 FROM reservations WHERE user_id=u.id);

-- Txn
BEGIN;
INSERT INTO loans (user_id,copy_id,checkout_date,due_date,status)
VALUES (1,1,CURRENT_DATE,CURRENT_DATE+INTERVAL '14 days','active');
UPDATE book_copies SET status='borrowed' WHERE id=1;
COMMIT;

BEGIN;
UPDATE loans SET return_date=CURRENT_DATE,status='returned' WHERE id=1;
UPDATE book_copies SET status='available' WHERE id=1;
INSERT INTO fines (user_id,loan_id,amount,reason,status,issued_date)
VALUES (1,1,7.50,'Overdue return','unpaid',CURRENT_DATE);
COMMIT;
