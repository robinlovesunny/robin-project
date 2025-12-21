import re
from urllib.parse import urljoin

import requests
from bs4 import BeautifulSoup
from django.core.management.base import BaseCommand
from intelligence.models import AppLeaderboard

class Command(BaseCommand):
    help = 'Syncs leaderboard data from trustmrr.com'

    def handle(self, *args, **options):
        self.stdout.write('Starting sync from trustmrr.com...')
        
        url = "https://trustmrr.com/"
        
        try:
            response = requests.get(
                url,
                headers={
                    'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
                },
                timeout=30
            )
            if response.status_code != 200:
                self.stderr.write(f"Failed to fetch page. Status code: {response.status_code}")
                return

            soup = BeautifulSoup(response.text, 'html.parser')

            tables = soup.find_all('table')
            if not tables:
                self.stderr.write("No tables found on page.")
                return

            leaderboard_table = None
            for table in tables:
                rows = table.find_all('tr')
                if len(rows) >= 51:
                    header_cells = [c.get_text(" ", strip=True) for c in rows[0].find_all(['th', 'td'])]
                    if header_cells[:2] == ['#', 'Startup']:
                        leaderboard_table = table
                        break

            if leaderboard_table is None:
                self.stderr.write("Leaderboard table not found.")
                return

            def parse_rank(value: str):
                value = (value or "").strip()
                if value == "🥇":
                    return 1
                if value == "🥈":
                    return 2
                if value == "🥉":
                    return 3
                m = re.search(r"\d+", value)
                return int(m.group(0)) if m else None

            synced_ranks = set()
            synced_count = 0

            for tr in leaderboard_table.find_all('tr')[1:]:
                tds = tr.find_all('td')
                if len(tds) < 5:
                    continue

                rank = parse_rank(tds[0].get_text(" ", strip=True))
                if not rank or rank > 50:
                    continue

                startup_anchor = tr.find('a', href=re.compile(r"^/startup/"))
                website_url = urljoin("https://trustmrr.com", startup_anchor["href"]) if startup_anchor and startup_anchor.get("href") else ""

                startup_cell = tds[1]
                name_el = startup_cell.select_one(".font-medium")
                status_el = startup_cell.select_one("span")
                desc_el = startup_cell.select_one(".text-xs")

                name = name_el.get_text(" ", strip=True) if name_el else startup_cell.get_text(" ", strip=True)
                status = status_el.get_text(" ", strip=True) if status_el else ""
                description = desc_el.get_text(" ", strip=True) if desc_el else ""

                founder = tds[2].get_text(" ", strip=True)
                revenue = tds[3].get_text(" ", strip=True)
                growth = tds[4].get_text(" ", strip=True).replace(" ", "")

                AppLeaderboard.objects.update_or_create(
                    rank=rank,
                    defaults={
                        'name': name,
                        'description': description,
                        'revenue': revenue,
                        'growth': growth,
                        'founder': founder,
                        'status': status,
                        'website_url': website_url,
                    }
                )

                synced_ranks.add(rank)
                synced_count += 1

            if synced_ranks:
                AppLeaderboard.objects.exclude(rank__in=synced_ranks).delete()

            self.stdout.write(self.style.SUCCESS(f'Successfully synced {synced_count} items.'))
            
        except Exception as e:
            self.stderr.write(f"Error during sync: {str(e)}")
