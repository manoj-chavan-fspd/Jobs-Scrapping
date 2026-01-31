import pymysql
import logging
import time
import random
from bs4 import BeautifulSoup
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from webdriver_manager.chrome import ChromeDriverManager

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

class IndeedScraperPro:
    def __init__(self):
        self.db_config = {
            "host": "localhost",
            "user": "root",
            "password": "Manoj@6323",
            "database": "indeeddb",
            "charset": "utf8mb4"
        }
        self.setup_driver()

    def setup_driver(self):
        options = Options()
        options.add_argument("--disable-blink-features=AutomationControlled")
        self.driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()), options=options)

    def save_to_db(self, data):
        try:
            db = pymysql.connect(**self.db_config)
            cur = db.cursor()
            query = """
            INSERT IGNORE INTO jobs_list(title, company, location, salary, job_type, posted_date, link)
            VALUES(%s, %s, %s, %s, %s, %s, %s)
            """
            cur.executemany(query, data)
            db.commit()
            logging.info(f"Done! {cur.rowcount} jobs saved to database.")
            db.close()
        except Exception as e:
            logging.error(f"Database Error: {e}")

    def scrape(self, job_keyword, pages=1):
        all_data = []
        for p in range(0, pages * 10, 10):
            url = f"https://in.indeed.com/jobs?q={job_keyword}&start={p}"
            self.driver.get(url)
            time.sleep(random.uniform(4, 7))
            
            self.driver.execute_script("window.scrollTo(0, 700);")
            
            soup = BeautifulSoup(self.driver.page_source, 'html.parser')
            cards = soup.select("div.job_seen_beacon")

            for card in cards:
                try:
                    title = card.select_one("h2.jobTitle span").text.strip()
                    company = card.select_one('span[data-testid="company-name"]').text.strip()
                    location = card.select_one('div[data-testid="text-location"]').text.strip()
                    salary_tag = card.select_one('div[data-testid="attribute_snippet_testid"]')
                    salary = salary_tag.text.strip() if salary_tag else "Not Disclosed"
                    meta_tags = card.select('div.metadata.css-5zy3db.eu481jn0')
                    j_type = meta_tags[1].text.strip() if len(meta_tags) > 1 else "N/A"
                    date_tag = card.select_one('span.date') or card.select_one('span[class*="myJobsState"]')
                    p_date = date_tag.text.strip() if date_tag else "Just Posted"

                    link = "https://in.indeed.com" + card.select_one("h2.jobTitle a")['href']

                    all_data.append([title, company, location, salary, j_type, p_date, link])
                except Exception:
                    continue
        
        self.save_to_db(all_data)

    def close(self):
        self.driver.quit()

if __name__ == "__main__":
    bot = IndeedScraperPro()
    try:
        bot.scrape("Django Developer", pages=2)
    finally:
        bot.close()