create database cvcdb;
use cvcdb;

CREATE TABLE useraccount (
    userid INT AUTO_INCREMENT PRIMARY KEY,
    firstname VARCHAR(50) NOT NULL,
    lastname VARCHAR(50) NOT NULL,
    email VARCHAR(100) UNIQUE NOT NULL,
    phone VARCHAR(20),
    passwordhash VARCHAR(255) NOT NULL,
    role ENUM('volunteer', 'organizationadmin') NOT NULL,
    datecreated DATETIME DEFAULT CURRENT_TIMESTAMP
);



CREATE TABLE interestarea (
    interestid INT AUTO_INCREMENT PRIMARY KEY,
    interestname VARCHAR(100) UNIQUE NOT NULL
);

CREATE TABLE userinterest (
    userid INT NOT NULL,
    interestid INT NOT NULL,
    PRIMARY KEY (userid, interestid),
    FOREIGN KEY (userid) REFERENCES useraccount(userid)
        ON DELETE CASCADE ON UPDATE CASCADE,
    FOREIGN KEY (interestid) REFERENCES interestarea(interestid)
        ON DELETE CASCADE ON UPDATE CASCADE
);


CREATE TABLE volunteer (
    volunteerid INT AUTO_INCREMENT PRIMARY KEY,
    userid INT UNIQUE NOT NULL,
    gender ENUM('male', 'female', 'other') NOT NULL,
    phone VARCHAR(20),
    address VARCHAR(255),
    dateregistered DATE DEFAULT (CURRENT_DATE),
    FOREIGN KEY (userid) REFERENCES useraccount(userid)
        ON DELETE CASCADE ON UPDATE CASCADE
);


CREATE TABLE organization (
    orgid INT AUTO_INCREMENT PRIMARY KEY,
    userid INT UNIQUE NOT NULL,
    orgname VARCHAR(100) NOT NULL,
    contactname VARCHAR(100),
    contactemail VARCHAR(100),
    contactphone VARCHAR(20),
    address VARCHAR(255),
    FOREIGN KEY (userid) REFERENCES useraccount(userid)
        ON DELETE CASCADE ON UPDATE CASCADE
);


CREATE TABLE skill (
    skillid INT AUTO_INCREMENT PRIMARY KEY,
    skillname VARCHAR(100) UNIQUE NOT NULL,
    description VARCHAR(255)
);

select * from skill;


CREATE TABLE volunteerskill (
    volunteerid INT NOT NULL,
    skillid INT NOT NULL,
    PRIMARY KEY (volunteerid, skillid),
    FOREIGN KEY (volunteerid) REFERENCES volunteer(volunteerid)
        ON DELETE CASCADE ON UPDATE CASCADE,
    FOREIGN KEY (skillid) REFERENCES skill(skillid)
        ON DELETE CASCADE ON UPDATE CASCADE
);


CREATE TABLE volunteeropportunity (
    opportunityid INT AUTO_INCREMENT PRIMARY KEY,
    orgid INT NOT NULL,
    title VARCHAR(100) NOT NULL,
    description VARCHAR(255),
    location VARCHAR(100),
    startdate DATE,
    enddate DATE,
    status ENUM('open', 'in progress', 'completed', 'closed') DEFAULT 'open',
    FOREIGN KEY (orgid) REFERENCES organization(orgid)
        ON DELETE CASCADE ON UPDATE CASCADE
);


CREATE TABLE volunteersignup (
    volunteerid INT NOT NULL,
    opportunityid INT NOT NULL,
    signupdate DATE DEFAULT (CURRENT_DATE),
    status ENUM('pending', 'accepted', 'completed', 'cancelled') DEFAULT 'pending',
    PRIMARY KEY (volunteerid, opportunityid),
    FOREIGN KEY (volunteerid) REFERENCES volunteer(volunteerid)
        ON DELETE CASCADE ON UPDATE CASCADE,
    FOREIGN KEY (opportunityid) REFERENCES volunteeropportunity(opportunityid)
        ON DELETE CASCADE ON UPDATE CASCADE
); 




