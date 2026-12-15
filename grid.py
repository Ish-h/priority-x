import requests
from bs4 import BeautifulSoup
def print_secretmessage(url):
  response=requests.get(url)
  soup=BeautifulSoup(response.text,'html.parser')
  table=soup.find('table')
  rows=table.find_all('tr')
  grid_data={}
  max_y=0
  max_x=0
  for row in rows[1:]:
    cols=row.find_all('td')
    if len(cols)==3:
      x=int(cols[0].get_text().strip())
      char=cols[1].get_text().strip()
      y=int(cols[2].get_text().strip())
      grid_data[(x,y)]=char
      if x>max_x:
        max_x=x
      if y>max_y:
        max_y=y
    for y in range(max_y,-1,-1):
      currentrow=""
      for x in range(max_x+1):
        if (x,y) in grid_data:
          currentrow+=grid_data[(x,y)]
        else:
          currentrow+=" "
      print (currentrow)
doc_url="https://docs.google.com/document/d/e/2PACX-1vSvM5gDlNvt7npYHhp_XfsJvuntUhq184By5xO_pA4b_gCWeXb6dM6ZxwN8rE6S4ghUsCj2VKR21oEP/pub"
print_secretmessage(doc_url)