import curl_cffi
import re
from typing import Optional
from .article_info import NormalArticleFields

s = curl_cffi.Session(impersonate='chrome')


def elsever_search(document_title: str, publication_title: str):
    """Elsevier搜索"""
    params = {
        'qs': document_title,
        'pub': publication_title,
        'origin': 'home',
        'zone': 'qSearch',
    }
    r = s.get('https://www.sciencedirect.com/search', params=params)
    token = re.findall(r'"searchToken":"(.*?)"', r.text)
    token = token[0] if token else ''
    params = {
        'qs': document_title,
        'pub': publication_title,
        't': token,
        'hostname': 'www.sciencedirect.com',
    }
    r = s.get('https://www.sciencedirect.com/search/api', params=params)
    if r.status_code == 200:
        try:
            response_data = r.json()
            return response_data.get('searchResults', [])
        except Exception as e:
            print(f"Error occurred: {e}")
    else:
        print(f"Request failed with status code: {r.status_code}")
        print(r.text)
    return None

def elsever_get_best_match(document_title: str, publication_title: str) -> Optional[NormalArticleFields]:
    """获取Elsevier最佳匹配的记录"""
    search_response = elsever_search(document_title, publication_title)
    if search_response and len(search_response) > 0:
        # 返回第一个记录作为最佳匹配
        record = search_response[0]
        # print(f"Elsevier search result: {record}")
        return NormalArticleFields(
            Author=', '.join([author.get('name') for author in record.get('authors', [])]),
            Title=record.get('title', '').replace('<em>', '').replace('</em>', ''),
            Journal=record.get('sourceTitle', '').replace('<em>', '').replace('</em>', ''),
            Year=record.get('publicationYear'),
            Volume=record.get('volumeIssue', ''),
            Number=record.get('issue', ''),
            Pages=f"{record['pages']['first']}-{record['pages']['last']}" if 'last' in record.get('pages', {}) else record.get('pages', {}).get('first', ''),
            DOI=record.get('doi'),
        )
    return None