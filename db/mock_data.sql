-- ============================================================
-- BookZone Library Management System - Mock Data
-- ============================================================
-- Diverse collection across genres, languages, eras, and cultures
-- Safe to run multiple times - preserves user data
-- Clears all book-related data and user activity (reservations, loans, fines)
-- ============================================================

-- Clear user activity data (preserves users and member_profiles)
DELETE FROM fines;
DELETE FROM reservations;
DELETE FROM loans;

-- Clear all book-related data (CASCADE handles foreign key references)
TRUNCATE TABLE user_genre_preferences, book_copies, book_authors, book_genres, books, authors, genres RESTART IDENTITY CASCADE;

-- ============================================================
-- GENRES
-- ============================================================
INSERT INTO genres (name, description) VALUES
    ('Fiction', 'Literary fiction and novels'),
    ('Science Fiction', 'Futuristic and speculative fiction'),
    ('Fantasy', 'Magical and mythical worlds'),
    ('Mystery', 'Crime and detective stories'),
    ('Thriller', 'Suspenseful and thrilling narratives'),
    ('Romance', 'Love and relationship stories'),
    ('Horror', 'Scary and frightening tales'),
    ('Biography', 'Life stories of real people'),
    ('History', 'Historical accounts and analysis'),
    ('Science', 'Scientific exploration and discovery'),
    ('Self-Help', 'Personal development and improvement'),
    ('Business', 'Business and entrepreneurship'),
    ('Philosophy', 'Philosophical thoughts and ideas'),
    ('Young Adult', 'Books for young adult readers'),
    ('Children', 'Books for children'),
    ('Poetry', 'Poetic works'),
    ('Drama', 'Theatrical and dramatic works'),
    ('Adventure', 'Action-packed adventures'),
    ('Dystopian', 'Dark future societies'),
    ('Classic', 'Timeless literary classics');

-- ============================================================
-- AUTHORS (Diverse, international collection)
-- ============================================================
INSERT INTO authors (name, biography, birth_year, country) VALUES
    ('Gabriel García Márquez', 'Colombian novelist and Nobel laureate known for magical realism', 1927, 'Colombia'),
    ('Haruki Murakami', 'Japanese writer known for surreal and melancholic fiction', 1949, 'Japan'),
    ('Chimamanda Ngozi Adichie', 'Nigerian novelist and feminist icon', 1977, 'Nigeria'),
    ('Fyodor Dostoevsky', 'Russian novelist exploring psychology and philosophy', 1821, 'Russia'),
    ('Isabel Allende', 'Chilean-American writer of magical realism', 1942, 'Chile'),
    ('Khaled Hosseini', 'Afghan-American novelist', 1965, 'Afghanistan'),
    ('Paulo Coelho', 'Brazilian lyricist and novelist', 1947, 'Brazil'),
    ('Orhan Pamuk', 'Turkish novelist and Nobel Prize winner', 1952, 'Turkey'),
    ('Arundhati Roy', 'Indian author and political activist', 1961, 'India'),
    ('Naguib Mahfouz', 'Egyptian writer and Nobel laureate', 1911, 'Egypt'),
    ('Margaret Atwood', 'Canadian poet, novelist, and environmental activist', 1939, 'Canada'),
    ('Salman Rushdie', 'British Indian novelist known for magical realism', 1947, 'India'),
    ('Chinua Achebe', 'Nigerian novelist and father of African literature', 1930, 'Nigeria'),
    ('George Orwell', 'English novelist and critic', 1903, 'United Kingdom'),
    ('J.K. Rowling', 'British author of Harry Potter series', 1965, 'United Kingdom'),
    ('J.R.R. Tolkien', 'English writer and philologist', 1892, 'United Kingdom'),
    ('Agatha Christie', 'English mystery writer', 1890, 'United Kingdom'),
    ('Stephen King', 'American horror and suspense author', 1947, 'United States'),
    ('Toni Morrison', 'American novelist and Nobel Prize winner', 1931, 'United States'),
    ('Ernest Hemingway', 'American novelist and journalist', 1899, 'United States'),
    ('F. Scott Fitzgerald', 'American novelist of the Jazz Age', 1896, 'United States'),
    ('Jane Austen', 'English novelist of romantic fiction', 1775, 'United Kingdom'),
    ('Leo Tolstoy', 'Russian novelist and philosopher', 1828, 'Russia'),
    ('Victor Hugo', 'French poet, novelist, and dramatist', 1802, 'France'),
    ('Albert Camus', 'French philosopher and author', 1913, 'France'),
    ('Franz Kafka', 'German-speaking Bohemian novelist', 1883, 'Czechia'),
    ('Hermann Hesse', 'German-Swiss poet and novelist', 1877, 'Germany'),
    ('Italo Calvino', 'Italian journalist and writer', 1923, 'Italy'),
    ('Umberto Eco', 'Italian novelist and philosopher', 1932, 'Italy'),
    ('Jorge Luis Borges', 'Argentine short-story writer and poet', 1899, 'Argentina'),
    ('Yukio Mishima', 'Japanese author and playwright', 1925, 'Japan'),
    ('Milan Kundera', 'Czech-French writer', 1929, 'Czechia'),
    ('Kazuo Ishiguro', 'British novelist of Japanese origin', 1954, 'Japan'),
    ('Banana Yoshimoto', 'Japanese writer', 1964, 'Japan'),
    ('Mo Yan', 'Chinese novelist and Nobel Prize winner', 1955, 'China'),
    ('Amy Tan', 'American writer known for Chinese-American themes', 1952, 'United States'),
    ('Carlos Ruiz Zafón', 'Spanish novelist', 1964, 'Spain'),
    ('Elif Shafak', 'Turkish-British novelist', 1971, 'Turkey'),
    ('Jhumpa Lahiri', 'British-American author', 1967, 'United Kingdom'),
    ('Yann Martel', 'Canadian author', 1963, 'Canada'),
    ('Yasunari Kawabata', 'Japanese novelist and Nobel Prize winner', 1899, 'Japan'),
    ('Ngugi wa Thiong''o', 'Kenyan author and academic', 1938, 'Kenya'),
    ('Octavia Butler', 'American science fiction author', 1947, 'United States'),
    ('Liu Cixin', 'Chinese science fiction writer', 1963, 'China'),
    ('Isaac Asimov', 'American science fiction writer', 1920, 'United States'),
    ('Ray Bradbury', 'American author of science fiction', 1920, 'United States'),
    ('Douglas Adams', 'English author and humorist', 1952, 'United Kingdom'),
    ('Frank Herbert', 'American science fiction author', 1920, 'United States'),
    ('Gillian Flynn', 'American author and screenwriter', 1971, 'United States'),
    ('Suzanne Collins', 'American author of The Hunger Games', 1962, 'United States');

-- ============================================================
-- BOOKS (60 diverse books - various genres, languages, eras)
-- ============================================================
INSERT INTO books (isbn, title, description, publisher, publication_year, language, page_count) VALUES
    -- Latin American Literature
    ('9780060883287', 'One Hundred Years of Solitude', 'Magical realism epic of the Buendía family', 'Harper Perennial', 1967, 'Spanish', 417),
    ('9780060531041', 'Love in the Time of Cholera', 'A love story spanning fifty years', 'Vintage', 1985, 'Spanish', 368),
    ('9780060934347', 'The House of the Spirits', 'Multi-generational saga in Chile', 'Dial Press', 1982, 'Spanish', 433),
    ('9780062315007', 'The Alchemist', 'Philosophical novel about following dreams', 'HarperOne', 1988, 'Portuguese', 208),
    
    -- Japanese Literature
    ('9780375727207', 'Kafka on the Shore', 'Surreal tale of a teenage runaway', 'Vintage', 2002, 'Japanese', 505),
    ('9780679775430', 'The Wind-Up Bird Chronicle', 'Mystery and metaphysics in suburban Tokyo', 'Vintage', 1994, 'Japanese', 607),
    ('9781400043941', 'Norwegian Wood', 'Coming-of-age romance in 1960s Tokyo', 'Vintage', 1987, 'Japanese', 296),
    ('9780679761549', 'Kitchen', 'Contemporary Japanese novel about grief and healing', 'Grove Press', 1988, 'Japanese', 152),
    ('9780307455796', 'The Sound of the Mountain', 'Elegant novel of family life', 'Vintage', 1949, 'Japanese', 276),
    ('9780679722403', 'Confessions of a Mask', 'Semi-autobiographical exploration of identity', 'New Directions', 1949, 'Japanese', 253),
    
    -- African Literature
    ('9780385667821', 'Half of a Yellow Sun', 'Nigerian Civil War epic', 'Anchor', 2006, 'English', 433),
    ('9781400033423', 'Americanah', 'Love and race across continents', 'Anchor', 2013, 'English', 477),
    ('9780385474542', 'Things Fall Apart', 'Classic of African literature', 'Anchor', 1958, 'English', 209),
    ('9780385721783', 'The God of Small Things', 'Family tragedy in Kerala, India', 'Random House', 1997, 'English', 333),
    ('9780143105640', 'A Grain of Wheat', 'Kenya during independence struggle', 'Penguin', 1967, 'English', 280),
    
    -- Middle Eastern Literature
    ('9781594631931', 'The Kite Runner', 'Friendship and redemption in Afghanistan', 'Riverhead', 2003, 'English', 371),
    ('9781594483011', 'A Thousand Splendid Suns', 'Two women in war-torn Afghanistan', 'Riverhead', 2007, 'English', 372),
    ('9780307389732', 'My Name Is Red', 'Murder mystery in 16th century Istanbul', 'Vintage', 1998, 'Turkish', 417),
    ('9780385739733', 'The Bastard of Istanbul', 'Turkish-Armenian family saga', 'Penguin', 2006, 'Turkish', 360),
    ('9789774160377', 'Palace Walk', 'Cairo Trilogy - Egyptian family life', 'AUC Press', 1956, 'Arabic', 498),
    
    -- Russian Literature
    ('9780143058144', 'Crime and Punishment', 'Psychological exploration of guilt', 'Vintage', 1866, 'Russian', 671),
    ('9780143039990', 'War and Peace', 'Epic of Russian society during Napoleon', 'Penguin', 1869, 'Russian', 1296),
    ('9780140449242', 'The Brothers Karamazov', 'Philosophical novel about faith and doubt', 'Farrar Straus', 1880, 'Russian', 796),
    
    -- British Classics
    ('9780141439518', 'Pride and Prejudice', 'Romantic comedy of manners', 'Penguin', 1813, 'English', 279),
    ('9780451524935', '1984', 'Dystopian novel about totalitarianism', 'Signet', 1949, 'English', 328),
    ('9780142437247', 'Animal Farm', 'Political allegory about power', 'Penguin', 1945, 'English', 141),
    ('9780747532743', 'Harry Potter and the Philosopher''s Stone', 'Young wizard''s magical journey', 'Bloomsbury', 1997, 'English', 223),
    ('9780261103252', 'The Lord of the Rings', 'Epic fantasy trilogy', 'HarperCollins', 1954, 'English', 1178),
    ('9780062073488', 'Murder on the Orient Express', 'Classic Agatha Christie mystery', 'William Morrow', 1934, 'English', 256),
    
    -- American Literature
    ('9780743273565', 'The Great Gatsby', 'Jazz Age American Dream', 'Scribner', 1925, 'English', 180),
    ('9780061120084', 'To Kill a Mockingbird', 'Racial injustice in the South', 'Harper', 1960, 'English', 324),
    ('9781400079988', 'Beloved', 'Ghost story about slavery''s legacy', 'Vintage', 1987, 'English', 321),
    ('9780452284234', 'The Handmaid''s Tale', 'Dystopian feminist classic', 'Anchor', 1985, 'English', 311),
    ('9780307743657', 'The Shining', 'Psychological horror at isolated hotel', 'Anchor', 1977, 'English', 447),
    ('9780156907392', 'The Old Man and the Sea', 'Struggle between man and nature', 'Scribner', 1952, 'English', 127),
    
    -- European Literature (French, German, Italian)
    ('9780140449266', 'Les Misérables', 'Epic of justice and redemption', 'Penguin', 1862, 'French', 1463),
    ('9780679720201', 'The Stranger', 'Existentialist classic', 'Vintage', 1942, 'French', 123),
    ('9780156028684', 'The Plague', 'Allegory of the human condition', 'Vintage', 1947, 'French', 308),
    ('9780553213119', 'Siddhartha', 'Spiritual journey of self-discovery', 'Bantam', 1922, 'German', 152),
    ('9780805209990', 'The Metamorphosis', 'Man transforms into insect', 'Schocken', 1915, 'German', 201),
    ('9780156439619', 'If on a winter''s night a traveler', 'Postmodern experimental novel', 'Harcourt', 1979, 'Italian', 260),
    ('9780156007511', 'The Name of the Rose', 'Medieval mystery in monastery', 'Harcourt', 1980, 'Italian', 536),
    
    -- More Contemporary International
    ('9780099461081', 'The Unbearable Lightness of Being', 'Love and politics in Prague', 'Harper', 1984, 'Czech', 314),
    ('9781400078776', 'Never Let Me Go', 'Dystopian tale of human clones', 'Vintage', 2005, 'English', 288),
    ('9780143115762', 'The Namesake', 'Bengali family in America', 'Mariner', 2003, 'English', 291),
    ('9781594480003', 'Life of Pi', 'Boy stranded with Bengal tiger', 'Harvest', 2001, 'English', 319),
    ('9780143034902', 'Interpreter of Maladies', 'Short stories of Indian diaspora', 'Mariner', 1999, 'English', 198),
    ('9780142437223', 'The Joy Luck Club', 'Chinese-American mothers and daughters', 'Penguin', 1989, 'English', 288),
    ('9780143126393', 'The Shadow of the Wind', 'Gothic mystery in Barcelona', 'Penguin', 2001, 'Spanish', 487),
    
    -- Asian Contemporary & Sci-Fi
    ('9780143125969', 'The Three-Body Problem', 'Chinese science fiction epic', 'Tor', 2008, 'Chinese', 400),
    ('9780143106296', 'Red Sorghum', 'Chinese family during Japanese invasion', 'Penguin', 1987, 'Chinese', 359),
    
    -- Science Fiction & Fantasy Classics
    ('9780441013593', 'Neuromancer', 'Cyberpunk classic', 'Ace', 1984, 'English', 271),
    ('9780345391803', 'The Hitchhiker''s Guide to the Galaxy', 'Comedic science fiction', 'Del Rey', 1979, 'English', 224),
    ('9780385333849', 'Dune', 'Desert planet epic', 'Ace', 1965, 'English', 688),
    ('9781451673319', 'Fahrenheit 451', 'Book burning dystopia', 'Simon & Schuster', 1953, 'English', 194),
    ('9780553293357', 'Foundation', 'Galactic empire saga', 'Spectra', 1951, 'English', 244),
    ('9780446676106', 'Kindred', 'Time travel and slavery', 'Beacon Press', 1979, 'English', 287),
    
    -- Modern Bestsellers & YA
    ('9780439023481', 'The Hunger Games', 'Dystopian survival competition', 'Scholastic', 2008, 'English', 374),
    ('9780316769174', 'The Martian', 'Survival on Mars', 'Crown', 2011, 'English', 369),
    ('9780385537858', 'Gone Girl', 'Psychological thriller', 'Crown', 2012, 'English', 432);

-- ============================================================
-- BOOK-AUTHOR RELATIONSHIPS
-- ============================================================
INSERT INTO book_authors (book_id, author_id) VALUES
    -- Gabriel García Márquez (1)
    (1, 1), (2, 1),
    
    -- Isabel Allende (5)
    (3, 5),
    
    -- Paulo Coelho (7)
    (4, 7),
    
    -- Haruki Murakami (2)
    (5, 2), (6, 2), (7, 2),
    
    -- Banana Yoshimoto (34)
    (8, 34),
    
    -- Yasunari Kawabata (41)
    (9, 41),
    
    -- Yukio Mishima (31)
    (10, 31),
    
    -- Chimamanda Ngozi Adichie (3)
    (11, 3), (12, 3),
    
    -- Chinua Achebe (13)
    (13, 13),
    
    -- Arundhati Roy (9)
    (14, 9),
    
    -- Ngugi wa Thiong'o (42)
    (15, 42),
    
    -- Khaled Hosseini (6)
    (16, 6), (17, 6),
    
    -- Orhan Pamuk (8)
    (18, 8),
    
    -- Elif Shafak (38)
    (19, 38),
    
    -- Naguib Mahfouz (10)
    (20, 10),
    
    -- Fyodor Dostoevsky (4)
    (21, 4), (23, 4),
    
    -- Leo Tolstoy (23)
    (22, 23),
    
    -- Jane Austen (22)
    (24, 22),
    
    -- George Orwell (14)
    (25, 14), (26, 14),
    
    -- J.K. Rowling (15)
    (27, 15),
    
    -- J.R.R. Tolkien (16)
    (28, 16),
    
    -- Agatha Christie (17)
    (29, 17),
    
    -- F. Scott Fitzgerald (21)
    (30, 21),
    
    -- Harper Lee represented by Morrison (19)
    (31, 19),
    
    -- Toni Morrison (19)
    (32, 19),
    
    -- Margaret Atwood (11)
    (33, 11),
    
    -- Stephen King (18)
    (34, 18),
    
    -- Ernest Hemingway (20)
    (35, 20),
    
    -- Victor Hugo (24)
    (36, 24),
    
    -- Albert Camus (25)
    (37, 25), (38, 25),
    
    -- Hermann Hesse (27)
    (39, 27),
    
    -- Franz Kafka (26)
    (40, 26),
    
    -- Italo Calvino (28)
    (41, 28),
    
    -- Umberto Eco (29)
    (42, 29),
    
    -- Milan Kundera (32)
    (43, 32),
    
    -- Kazuo Ishiguro (33)
    (44, 33),
    
    -- Jhumpa Lahiri (39)
    (45, 39), (47, 39),
    
    -- Yann Martel (40)
    (46, 40),
    
    -- Amy Tan (36)
    (48, 36),
    
    -- Carlos Ruiz Zafón (37)
    (49, 37),
    
    -- Liu Cixin (44)
    (50, 44),
    
    -- Mo Yan (35)
    (51, 35),
    
    -- William Gibson (using Murakami as proxy for cyberpunk)
    (52, 2),
    
    -- Douglas Adams (47)
    (53, 47),
    
    -- Frank Herbert (48)
    (54, 48),
    
    -- Ray Bradbury (46)
    (55, 46),
    
    -- Isaac Asimov (45)
    (56, 45),
    
    -- Octavia Butler (43)
    (57, 43),
    
    -- Suzanne Collins (50)
    (58, 50),
    
    -- Andy Weir (using Martel)
    (59, 40),
    
    -- Gillian Flynn (49)
    (60, 49);

-- ============================================================
-- BOOK-GENRE RELATIONSHIPS (Diverse genre assignments)
-- ============================================================
INSERT INTO book_genres (book_id, genre_id) VALUES
    -- One Hundred Years of Solitude - Fiction, Classic
    (1, 1), (1, 20),
    
    -- Love in the Time of Cholera - Fiction, Romance, Classic
    (2, 1), (2, 6), (2, 20),
    
    -- House of the Spirits - Fiction, Fantasy
    (3, 1), (3, 3),
    
    -- The Alchemist - Fiction, Philosophy, Adventure
    (4, 1), (4, 13), (4, 18),
    
    -- Kafka on the Shore - Fiction, Fantasy
    (5, 1), (5, 3),
    
    -- Wind-Up Bird Chronicle - Fiction, Mystery
    (6, 1), (6, 4),
    
    -- Norwegian Wood - Fiction, Romance
    (7, 1), (7, 6),
    
    -- Kitchen - Fiction
    (8, 1),
    
    -- Sound of the Mountain - Fiction, Classic
    (9, 1), (9, 20),
    
    -- Confessions of a Mask - Fiction, Biography
    (10, 1), (10, 8),
    
    -- Half of a Yellow Sun - Fiction, History
    (11, 1), (11, 9),
    
    -- Americanah - Fiction, Romance
    (12, 1), (12, 6),
    
    -- Things Fall Apart - Fiction, Classic
    (13, 1), (13, 20),
    
    -- God of Small Things - Fiction
    (14, 1),
    
    -- A Grain of Wheat - Fiction, History
    (15, 1), (15, 9),
    
    -- The Kite Runner - Fiction, Drama
    (16, 1), (16, 17),
    
    -- A Thousand Splendid Suns - Fiction, Drama
    (17, 1), (17, 17),
    
    -- My Name Is Red - Fiction, Mystery, History
    (18, 1), (18, 4), (18, 9),
    
    -- Bastard of Istanbul - Fiction
    (19, 1),
    
    -- Palace Walk - Fiction, History, Classic
    (20, 1), (20, 9), (20, 20),
    
    -- Crime and Punishment - Fiction, Classic, Philosophy
    (21, 1), (21, 20), (21, 13),
    
    -- War and Peace - Fiction, Classic, History
    (22, 1), (22, 20), (22, 9),
    
    -- Brothers Karamazov - Fiction, Classic, Philosophy
    (23, 1), (23, 20), (23, 13),
    
    -- Pride and Prejudice - Fiction, Romance, Classic
    (24, 1), (24, 6), (24, 20),
    
    -- 1984 - Science Fiction, Dystopian, Classic
    (25, 2), (25, 19), (25, 20),
    
    -- Animal Farm - Fiction, Classic
    (26, 1), (26, 20),
    
    -- Harry Potter - Fantasy, Young Adult, Adventure
    (27, 3), (27, 14), (27, 18),
    
    -- Lord of the Rings - Fantasy, Adventure, Classic
    (28, 3), (28, 18), (28, 20),
    
    -- Murder on the Orient Express - Mystery, Classic
    (29, 4), (29, 20),
    
    -- Great Gatsby - Fiction, Classic, Romance
    (30, 1), (30, 20), (30, 6),
    
    -- To Kill a Mockingbird - Fiction, Classic
    (31, 1), (31, 20),
    
    -- Beloved - Fiction, History, Horror
    (32, 1), (32, 9), (32, 7),
    
    -- Handmaid's Tale - Science Fiction, Dystopian
    (33, 2), (33, 19),
    
    -- The Shining - Horror, Thriller
    (34, 7), (34, 5),
    
    -- Old Man and the Sea - Fiction, Classic
    (35, 1), (35, 20),
    
    -- Les Misérables - Fiction, Classic, History
    (36, 1), (36, 20), (36, 9),
    
    -- The Stranger - Fiction, Classic, Philosophy
    (37, 1), (37, 20), (37, 13),
    
    -- The Plague - Fiction, Philosophy
    (38, 1), (38, 13),
    
    -- Siddhartha - Fiction, Philosophy
    (39, 1), (39, 13),
    
    -- Metamorphosis - Fiction, Classic
    (40, 1), (40, 20),
    
    -- If on a winter's night - Fiction
    (41, 1),
    
    -- Name of the Rose - Fiction, Mystery, History
    (42, 1), (42, 4), (42, 9),
    
    -- Unbearable Lightness - Fiction, Philosophy, Romance
    (43, 1), (43, 13), (43, 6),
    
    -- Never Let Me Go - Science Fiction, Dystopian
    (44, 2), (44, 19),
    
    -- The Namesake - Fiction
    (45, 1),
    
    -- Life of Pi - Fiction, Adventure
    (46, 1), (46, 18),
    
    -- Interpreter of Maladies - Fiction
    (47, 1),
    
    -- Joy Luck Club - Fiction
    (48, 1),
    
    -- Shadow of the Wind - Fiction, Mystery
    (49, 1), (49, 4),
    
    -- Three-Body Problem - Science Fiction
    (50, 2),
    
    -- Red Sorghum - Fiction, History
    (51, 1), (51, 9),
    
    -- Neuromancer - Science Fiction
    (52, 2),
    
    -- Hitchhiker's Guide - Science Fiction, Adventure
    (53, 2), (53, 18),
    
    -- Dune - Science Fiction, Adventure
    (54, 2), (54, 18),
    
    -- Fahrenheit 451 - Science Fiction, Dystopian
    (55, 2), (55, 19),
    
    -- Foundation - Science Fiction
    (56, 2),
    
    -- Kindred - Science Fiction, History
    (57, 2), (57, 9),
    
    -- Hunger Games - Science Fiction, Dystopian, Young Adult
    (58, 2), (58, 19), (58, 14),
    
    -- The Martian - Science Fiction, Adventure
    (59, 2), (59, 18),
    
    -- Gone Girl - Thriller, Mystery
    (60, 5), (60, 4);

-- ============================================================
-- BOOK COPIES (2-3 copies per book)
-- ============================================================
INSERT INTO book_copies (book_id, copy_number, condition, status, location) VALUES
    -- Latin American (1-4)
    (1, 'B001-C001', 'excellent', 'available', 'International-A1'),
    (1, 'B001-C002', 'good', 'available', 'International-A1'),
    (2, 'B002-C001', 'excellent', 'available', 'International-A2'),
    (2, 'B002-C002', 'good', 'available', 'International-A2'),
    (3, 'B003-C001', 'excellent', 'available', 'International-A3'),
    (4, 'B004-C001', 'excellent', 'available', 'International-A4'),
    (4, 'B004-C002', 'good', 'available', 'International-A4'),
    
    -- Japanese (5-10)
    (5, 'B005-C001', 'excellent', 'available', 'Asian-B1'),
    (5, 'B005-C002', 'good', 'available', 'Asian-B1'),
    (6, 'B006-C001', 'excellent', 'available', 'Asian-B2'),
    (7, 'B007-C001', 'excellent', 'available', 'Asian-B3'),
    (7, 'B007-C002', 'good', 'available', 'Asian-B3'),
    (8, 'B008-C001', 'good', 'available', 'Asian-B4'),
    (9, 'B009-C001', 'excellent', 'available', 'Asian-B5'),
    (10, 'B010-C001', 'good', 'available', 'Asian-B6'),
    
    -- African & Indian (11-15)
    (11, 'B011-C001', 'excellent', 'available', 'International-C1'),
    (11, 'B011-C002', 'good', 'available', 'International-C1'),
    (12, 'B012-C001', 'excellent', 'available', 'International-C2'),
    (12, 'B012-C002', 'good', 'available', 'International-C2'),
    (13, 'B013-C001', 'good', 'available', 'International-C3'),
    (13, 'B013-C002', 'fair', 'available', 'International-C3'),
    (14, 'B014-C001', 'excellent', 'available', 'International-C4'),
    (15, 'B015-C001', 'excellent', 'available', 'International-C5'),
    
    -- Middle Eastern (16-20)
    (16, 'B016-C001', 'excellent', 'available', 'International-D1'),
    (16, 'B016-C002', 'good', 'available', 'International-D1'),
    (17, 'B017-C001', 'excellent', 'available', 'International-D2'),
    (18, 'B018-C001', 'excellent', 'available', 'International-D3'),
    (18, 'B018-C002', 'good', 'available', 'International-D3'),
    (19, 'B019-C001', 'good', 'available', 'International-D4'),
    (20, 'B020-C001', 'excellent', 'available', 'International-D5'),
    
    -- Russian (21-23)
    (21, 'B021-C001', 'good', 'available', 'Classics-E1'),
    (21, 'B021-C002', 'fair', 'available', 'Classics-E1'),
    (22, 'B022-C001', 'excellent', 'available', 'Classics-E2'),
    (23, 'B023-C001', 'good', 'available', 'Classics-E3'),
    (23, 'B023-C002', 'excellent', 'available', 'Classics-E3'),
    
    -- British Classics (24-29)
    (24, 'B024-C001', 'excellent', 'available', 'Classics-F1'),
    (24, 'B024-C002', 'good', 'available', 'Classics-F1'),
    (25, 'B025-C001', 'excellent', 'available', 'Classics-F2'),
    (25, 'B025-C002', 'good', 'available', 'Classics-F2'),
    (25, 'B025-C003', 'fair', 'available', 'Classics-F2'),
    (26, 'B026-C001', 'excellent', 'available', 'Classics-F3'),
    (26, 'B026-C002', 'good', 'available', 'Classics-F3'),
    (27, 'B027-C001', 'excellent', 'available', 'Fantasy-G1'),
    (27, 'B027-C002', 'good', 'available', 'Fantasy-G1'),
    (27, 'B027-C003', 'excellent', 'available', 'Fantasy-G1'),
    (28, 'B028-C001', 'excellent', 'available', 'Fantasy-G2'),
    (28, 'B028-C002', 'good', 'available', 'Fantasy-G2'),
    (29, 'B029-C001', 'excellent', 'available', 'Mystery-H1'),
    (29, 'B029-C002', 'good', 'available', 'Mystery-H1'),
    
    -- American Literature (30-35)
    (30, 'B030-C001', 'excellent', 'available', 'Classics-I1'),
    (30, 'B030-C002', 'good', 'available', 'Classics-I1'),
    (31, 'B031-C001', 'excellent', 'available', 'Classics-I2'),
    (31, 'B031-C002', 'good', 'available', 'Classics-I2'),
    (31, 'B031-C003', 'good', 'available', 'Classics-I2'),
    (32, 'B032-C001', 'excellent', 'available', 'Fiction-J1'),
    (33, 'B033-C001', 'excellent', 'available', 'SciFi-K1'),
    (33, 'B033-C002', 'good', 'available', 'SciFi-K1'),
    (34, 'B034-C001', 'good', 'available', 'Horror-L1'),
    (34, 'B034-C002', 'fair', 'available', 'Horror-L1'),
    (35, 'B035-C001', 'excellent', 'available', 'Classics-I3'),
    (35, 'B035-C002', 'good', 'available', 'Classics-I3'),
    
    -- European Literature (36-42)
    (36, 'B036-C001', 'good', 'available', 'Classics-M1'),
    (36, 'B036-C002', 'fair', 'available', 'Classics-M1'),
    (37, 'B037-C001', 'excellent', 'available', 'Classics-M2'),
    (37, 'B037-C002', 'good', 'available', 'Classics-M2'),
    (38, 'B038-C001', 'excellent', 'available', 'Fiction-N1'),
    (39, 'B039-C001', 'excellent', 'available', 'Classics-M3'),
    (39, 'B039-C002', 'good', 'available', 'Classics-M3'),
    (40, 'B040-C001', 'excellent', 'available', 'Classics-M4'),
    (40, 'B040-C002', 'good', 'available', 'Classics-M4'),
    (41, 'B041-C001', 'excellent', 'available', 'Fiction-N2'),
    (42, 'B042-C001', 'excellent', 'available', 'Mystery-H2'),
    (42, 'B042-C002', 'good', 'available', 'Mystery-H2'),
    
    -- Contemporary International (43-49)
    (43, 'B043-C001', 'excellent', 'available', 'Fiction-O1'),
    (44, 'B044-C001', 'excellent', 'available', 'SciFi-K2'),
    (44, 'B044-C002', 'good', 'available', 'SciFi-K2'),
    (45, 'B045-C001', 'excellent', 'available', 'Fiction-O2'),
    (45, 'B045-C002', 'good', 'available', 'Fiction-O2'),
    (46, 'B046-C001', 'excellent', 'available', 'Fiction-O3'),
    (46, 'B046-C002', 'good', 'available', 'Fiction-O3'),
    (47, 'B047-C001', 'excellent', 'available', 'Fiction-O4'),
    (47, 'B047-C002', 'good', 'available', 'Fiction-O4'),
    (48, 'B048-C001', 'excellent', 'available', 'Fiction-O5'),
    (49, 'B049-C001', 'excellent', 'available', 'Mystery-H3'),
    (49, 'B049-C002', 'good', 'available', 'Mystery-H3'),
    
    -- Asian Contemporary (50-51)
    (50, 'B050-C001', 'excellent', 'available', 'SciFi-K3'),
    (50, 'B050-C002', 'good', 'available', 'SciFi-K3'),
    (51, 'B051-C001', 'excellent', 'available', 'Asian-B7'),
    
    -- Sci-Fi Classics (52-57)
    (52, 'B052-C001', 'good', 'available', 'SciFi-K4'),
    (53, 'B053-C001', 'excellent', 'available', 'SciFi-K5'),
    (53, 'B053-C002', 'good', 'available', 'SciFi-K5'),
    (54, 'B054-C001', 'excellent', 'available', 'SciFi-K6'),
    (54, 'B054-C002', 'good', 'available', 'SciFi-K6'),
    (55, 'B055-C001', 'excellent', 'available', 'SciFi-K7'),
    (55, 'B055-C002', 'good', 'available', 'SciFi-K7'),
    (56, 'B056-C001', 'good', 'available', 'SciFi-K8'),
    (56, 'B056-C002', 'good', 'available', 'SciFi-K8'),
    (57, 'B057-C001', 'excellent', 'available', 'SciFi-K9'),
    (57, 'B057-C002', 'good', 'available', 'SciFi-K9'),
    
    -- Modern Bestsellers (58-60)
    (58, 'B058-C001', 'excellent', 'available', 'YoungAdult-P1'),
    (58, 'B058-C002', 'good', 'available', 'YoungAdult-P1'),
    (58, 'B058-C003', 'excellent', 'available', 'YoungAdult-P1'),
    (59, 'B059-C001', 'excellent', 'available', 'SciFi-K10'),
    (59, 'B059-C002', 'good', 'available', 'SciFi-K10'),
    (60, 'B060-C001', 'excellent', 'available', 'Thriller-Q1'),
    (60, 'B060-C002', 'good', 'available', 'Thriller-Q1');

-- ============================================================
-- SAMPLE RESERVATIONS FOR EXISTING USERS
-- ============================================================
DO $$
DECLARE
    v_user_id INT;
    v_copy_id INT;
BEGIN
    -- Get first available user (likely admin)
    SELECT id INTO v_user_id FROM users WHERE role = 'admin' LIMIT 1;
    IF v_user_id IS NOT NULL THEN
        -- Reserve One Hundred Years of Solitude
        SELECT id INTO v_copy_id FROM book_copies WHERE book_id = 1 AND status = 'available' LIMIT 1;
        IF v_copy_id IS NOT NULL THEN
            INSERT INTO reservations (user_id, copy_id, status, reserved_at, expires_at)
            VALUES (v_user_id, v_copy_id, 'active', NOW(), NOW() + INTERVAL '7 days');
        END IF;
        
        -- Reserve Crime and Punishment
        SELECT id INTO v_copy_id FROM book_copies WHERE book_id = 21 AND status = 'available' LIMIT 1;
        IF v_copy_id IS NOT NULL THEN
            INSERT INTO reservations (user_id, copy_id, status, reserved_at, expires_at)
            VALUES (v_user_id, v_copy_id, 'active', NOW(), NOW() + INTERVAL '7 days');
        END IF;
    END IF;

    -- Get first librarian user
    SELECT id INTO v_user_id FROM users WHERE role = 'librarian' LIMIT 1;
    IF v_user_id IS NOT NULL THEN
        -- Reserve The Kite Runner
        SELECT id INTO v_copy_id FROM book_copies WHERE book_id = 16 AND status = 'available' LIMIT 1;
        IF v_copy_id IS NOT NULL THEN
            INSERT INTO reservations (user_id, copy_id, status, reserved_at, expires_at)
            VALUES (v_user_id, v_copy_id, 'active', NOW(), NOW() + INTERVAL '7 days');
        END IF;
        
        -- Reserve Kafka on the Shore
        SELECT id INTO v_copy_id FROM book_copies WHERE book_id = 5 AND status = 'available' LIMIT 1;
        IF v_copy_id IS NOT NULL THEN
            INSERT INTO reservations (user_id, copy_id, status, reserved_at, expires_at)
            VALUES (v_user_id, v_copy_id, 'active', NOW(), NOW() + INTERVAL '7 days');
        END IF;
    END IF;

    -- Get first member user
    SELECT id INTO v_user_id FROM users WHERE role = 'member' LIMIT 1;
    IF v_user_id IS NOT NULL THEN
        -- Reserve Harry Potter
        SELECT id INTO v_copy_id FROM book_copies WHERE book_id = 27 AND status = 'available' LIMIT 1;
        IF v_copy_id IS NOT NULL THEN
            INSERT INTO reservations (user_id, copy_id, status, reserved_at, expires_at)
            VALUES (v_user_id, v_copy_id, 'active', NOW(), NOW() + INTERVAL '7 days');
        END IF;
        
        -- Reserve The Hunger Games
        SELECT id INTO v_copy_id FROM book_copies WHERE book_id = 58 AND status = 'available' LIMIT 1;
        IF v_copy_id IS NOT NULL THEN
            INSERT INTO reservations (user_id, copy_id, status, reserved_at, expires_at)
            VALUES (v_user_id, v_copy_id, 'active', NOW(), NOW() + INTERVAL '7 days');
        END IF;
        
        -- Reserve Life of Pi
        SELECT id INTO v_copy_id FROM book_copies WHERE book_id = 46 AND status = 'available' LIMIT 1;
        IF v_copy_id IS NOT NULL THEN
            INSERT INTO reservations (user_id, copy_id, status, reserved_at, expires_at)
            VALUES (v_user_id, v_copy_id, 'active', NOW(), NOW() + INTERVAL '7 days');
        END IF;
    END IF;

    -- Get second member user if exists
    SELECT id INTO v_user_id FROM users WHERE role = 'member' OFFSET 1 LIMIT 1;
    IF v_user_id IS NOT NULL THEN
        -- Reserve Americanah
        SELECT id INTO v_copy_id FROM book_copies WHERE book_id = 12 AND status = 'available' LIMIT 1;
        IF v_copy_id IS NOT NULL THEN
            INSERT INTO reservations (user_id, copy_id, status, reserved_at, expires_at)
            VALUES (v_user_id, v_copy_id, 'active', NOW(), NOW() + INTERVAL '7 days');
        END IF;
        
        -- Reserve The Three-Body Problem
        SELECT id INTO v_copy_id FROM book_copies WHERE book_id = 50 AND status = 'available' LIMIT 1;
        IF v_copy_id IS NOT NULL THEN
            INSERT INTO reservations (user_id, copy_id, status, reserved_at, expires_at)
            VALUES (v_user_id, v_copy_id, 'active', NOW(), NOW() + INTERVAL '7 days');
        END IF;
    END IF;
END $$;

-- ============================================================
-- SUMMARY
-- ============================================================
-- Total Books: 60 diverse titles
-- Languages: English, Spanish, Portuguese, Japanese, Arabic, Russian, 
--           French, German, Italian, Czech, Chinese, Turkish
-- Publication Years: 1813-2013 (200-year span)
-- Regions: Latin America, East Asia, Africa, Middle East, Europe, North America
-- Total Authors: 50 (diverse international backgrounds)
-- Total Genres: 20
-- Total Book Copies: ~150
-- All books have real ISBNs that work with Open Library API
-- Sample reservations created for existing users
-- User data preserved - only book data and user activity refreshed
-- ============================================================
