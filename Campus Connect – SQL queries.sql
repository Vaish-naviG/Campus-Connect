-- Campus Connect – SQL queries

-- SELECT: Retrieve all records from the user table.
SELECT * FROM auth_user;

-- SELECT: Retrieve all available clubs.
SELECT * FROM clubmembership_club;

-- WHERE: Filter records based on membership status.
SELECT * FROM clubmembership_membership
WHERE status = 'Approved';

-- WHERE: Display requests awaiting approval.
SELECT * FROM clubmembership_membership
WHERE status = 'Pending';

-- ORDER BY: Sort membership requests by date.
SELECT * FROM clubmembership_membership
ORDER BY joined_at DESC;

-- DISTINCT: Display each status only once.
SELECT DISTINCT status
FROM clubmembership_membership;

-- COUNT(): Count the total number of membership records.
SELECT COUNT(*) AS total_requests
FROM clubmembership_membership;

-- SUM(): Calculate the combined capacity of all activities.
SELECT SUM(capacity) AS total_capacity
FROM clubmembership_activity;

-- GROUP BY: Group membership records according to club.
SELECT
    c.name AS club_name,
    COUNT(m.id) AS total_requests
FROM clubmembership_club c
LEFT JOIN clubmembership_membership m
    ON c.id = m.club_id
GROUP BY c.id, c.name;

-- HAVING: Filter grouped results based on a condition.
SELECT
    c.name AS club_name,
    COUNT(m.id) AS total_requests
FROM clubmembership_club c
JOIN clubmembership_membership m
    ON c.id = m.club_id
GROUP BY c.id, c.name
HAVING COUNT(m.id) > 2;

-- INNER JOIN: Display activities with their club names
SELECT
    a.title AS activity_name,
    c.name AS club_name,
    a.venue,
    a.capacity
FROM clubmembership_activity a
INNER JOIN clubmembership_club c
ON a.club_id = c.id;

-- INNER JOIN: Retrieve matching records from three tables.
SELECT
    u.username,
    u.first_name,
    u.last_name,
    c.name AS club_name,
    m.status,
    m.reason
FROM clubmembership_membership m
INNER JOIN auth_user u
    ON m.student_id = u.id
INNER JOIN clubmembership_club c
    ON m.club_id = c.id;

-- MULTI-TABLE JOIN: Combine registration, user,activity and club information.
SELECT
    u.username,
    a.title AS activity,
    c.name AS club_name,
    ar.status
FROM clubmembership_activityregistration ar
JOIN auth_user u
    ON ar.student_id = u.id
JOIN clubmembership_activity a
    ON ar.activity_id = a.id
JOIN clubmembership_club c
    ON a.club_id = c.id;
	
-- LEFT JOIN: Display every club, even if it has no requests.
SELECT
    c.name AS club_name,
    u.username,
    m.status
FROM clubmembership_club c
LEFT JOIN clubmembership_membership m
    ON c.id = m.club_id
LEFT JOIN auth_user u
    ON m.student_id = u.id;
	
-- SUBQUERY: Find users whose IDs exist in the approved membership records.
SELECT username
FROM auth_user
WHERE id IN (
    SELECT student_id
    FROM clubmembership_membership
    WHERE status = 'Approved'
);

-- SUBQUERY: Find clubs whose IDs do not exist in the membership table.
SELECT name
FROM clubmembership_club
WHERE id NOT IN (
    SELECT club_id
    FROM clubmembership_membership
);

-- INSERT: Add a temporary membership request. ROLLBACK will restore the original database.
BEGIN TRANSACTION;

INSERT INTO clubmembership_membership
    (student_id, club_id, status, reason, agreed_to_rules, joined_at)
SELECT
    u.id,
    c.id,
    'Pending',
    'SQL demonstration',
    1,
    datetime('now')
FROM auth_user u, clubmembership_club c
WHERE u.username = 'Student01'
AND c.name = 'Photography Club';

SELECT *
FROM clubmembership_membership
WHERE reason = 'SQL demonstration';
-- ROLLBACK: Cancel the temporary insertion.
ROLLBACK;

-- update Modify an existing membership reason.
BEGIN TRANSACTION;

UPDATE clubmembership_membership
SET reason = 'Updated for SQL demonstration'
WHERE student_id = (
    SELECT id FROM auth_user
    WHERE username = 'Vaish'
)
AND club_id = (
    SELECT id FROM clubmembership_club
    WHERE name = 'Music Club'
);

SELECT *
FROM clubmembership_membership
WHERE reason = 'Updated for SQL demonstration';
-- ROLLBACK: Undo the temporary update.
ROLLBACK;

-- DELETE: Temporarily remove Vaish's Music Club request.
BEGIN TRANSACTION;

DELETE FROM clubmembership_membership
WHERE student_id = (
    SELECT id FROM auth_user
    WHERE username = 'Vaish'
)
AND club_id = (
    SELECT id FROM clubmembership_club
    WHERE name = 'Music Club'
);

SELECT *
FROM clubmembership_membership;
ROLLBACK;

-- Display all application tables
SELECT name
FROM sqlite_master
WHERE type = 'table'
AND name LIKE 'clubmembership_%'
ORDER BY name;

-- Count the application tables
SELECT COUNT(*) AS total_application_tables
FROM sqlite_master
WHERE type = 'table'
AND name LIKE 'clubmembership_%';
-- Display the CREATE TABLE statements
SELECT name, sql
FROM sqlite_master
WHERE type = 'table'
AND name LIKE 'clubmembership_%'
ORDER BY name;

UPDATE auth_user SET first_name='Vaish',last_name='G' WHERE username='Vaish';
UPDATE auth_user SET first_name='Student',last_name='One' WHERE username='Student01';
UPDATE auth_user SET first_name='Student',last_name='Two' WHERE username='Student02';
UPDATE auth_user SET first_name='Student',last_name='Three' WHERE username='Student03';
UPDATE auth_user SET first_name='Sri',last_name='Divya' WHERE username='Sri';

SELECT *
FROM auth_user;


UPDATE auth_user
SET first_name = 'Admin',
    last_name = 'User'
WHERE username = 'admin';
SELECT username, first_name, last_name
FROM auth_user
WHERE username = 'admin';

UPDATE auth_user
SET first_name ='Vaish',
last_name='G'
WHERE username='Vaish';
select*from clubmembership_club;

insert into clubmembership_club values(5,'Drama','Stage plays and street theatre','images/coding.png','Drama Club')

DELETE FROM clubmembership_club
WHERE name = 'Drama Club';

delete from auth_user where username='faazi'
