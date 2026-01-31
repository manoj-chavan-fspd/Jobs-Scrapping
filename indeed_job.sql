create database indeeddb;

 use indeeddb;
 create table jobs_list(
 id int auto_increment primary key,
 title varchar(255),
 company varchar(255),
 location varchar(255),
 link TEXT,
 scraped_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
 UNIQUE(link(255))
);

ALTER TABLE jobs_list 
ADD COLUMN salary VARCHAR(100) AFTER location,
ADD COLUMN job_type VARCHAR(50) AFTER salary,
ADD COLUMN posted_date VARCHAR(100) AFTER job_type;
select * from jobs_list;