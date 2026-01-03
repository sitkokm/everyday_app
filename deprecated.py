import requests
from bs4 import BeautifulSoup

# ----------- read only method  -----------
SHEET_ID = "1KURnHLSlHprBAHpq-4H8row-o3NzjTR1iLaHNLfMzQQ"
GID = "414827253"

def read_only_scrape(sheet_id, gid, headers=True) -> pd.DataFrame:
    """
    Scrapes data from a Google Spreadsheet and returns it as a pandas DataFrame.
    """
    url = f'https://docs.google.com/spreadsheets/u/0/d/{sheet_id}/gviz/tq?tqx=out:html&tq=&gid={gid}'
    html = requests.get(url).text
    soup = BeautifulSoup(html, 'lxml')

    tables = soup.find_all('table')
    if not tables:
        raise ValueError("No <table> elements found in Google Sheets HTML. "
                         "The sheet may not be published or the URL is incorrect.")

    table = tables[0]
    rows = [[td.text.strip() for td in row.find_all("td")] for row in table.find_all('tr')]

    raw_header = rows[0]
    all_empty = all(h.strip() == "" for h in raw_header)

    if headers:
        if all_empty:
            # promote first non-empty row to header
            new_header = rows[1]
            df = pd.DataFrame(rows[2:], columns=new_header)
        else:
            df = pd.DataFrame(rows[1:], columns=raw_header)
    else:
        df = pd.DataFrame(rows)

    # clean column names
    df.columns = df.columns.astype(str).str.strip()
    return df