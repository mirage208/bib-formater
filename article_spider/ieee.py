import requests
from dataclasses import dataclass
from typing import List, Optional, Dict, Any
from bibtexparser.model import Field

from .article_info import NormalArticleFields


def ieee_search(document_title: str, publication_title: str) -> dict:
    """使用 IEEE API 搜索文档"""
    headers = {
    'accept': 'application/json, text/plain, */*',
    'origin': 'https://ieeexplore.ieee.org',
    'user-agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/138.0.0.0 Safari/537.36',
}
    
    json_data = {
        'action': 'search',
        'newsearch': True,
        'matchBoolean': True,
        'queryText': f'("Document Title":{document_title}) AND ("Publication Title":{publication_title})' if publication_title else f'"Document Title":{document_title}',
        'highlight': True,
        'returnFacets': [
            'ALL',
        ],
        'returnType': 'SEARCH',
        'matchPubs': True,
    }

    response = requests.post('https://ieeexplore.ieee.org/rest/search', headers=headers, json=json_data)

    # 解析响应数据
    if response.status_code == 200:
        try:
            response_data = response.json()
            
            # # 打印记录信息
            # for record in response_data.get('records', []):
            #     print(f"标题: {record.get('articleTitle')}")
            #     print(f"作者: {', '.join([author.get('preferredName') for author in record.get('authors', [])])}")
            #     print(f"期刊: {record.get('publicationTitle')}")
            #     print(f"年份: {record.get('publicationYear')}")
            #     print(f"卷: {record.get('volume')}")
            #     print(f"页码: {record.get('startPage')}-{record.get('endPage')}")
            #     print(f"DOI: {record.get('doi')}")
                
            #     print("-" * 50)
            return response_data.get('records', [])
        except Exception as e:
            print(f"解析响应数据时出错: {e}")
    else:
        print(f"请求失败: {response.status_code}")
        print(response.text)
    return None


def ieee_get_best_match(document_title: str, publication_title: str) -> Optional[NormalArticleFields]:
    """获取最佳匹配的记录"""
    search_response = ieee_search(document_title, publication_title)
    if search_response and len(search_response) > 0:
        # 返回第一个记录作为最佳匹配
        record = search_response[0]
        return NormalArticleFields(
            Author=', '.join([author.get('preferredName') for author in record.get('authors', [])]),
            Title=record.get('articleTitle'),
            Journal=record.get('publicationTitle').replace('[::', '').replace('::]', ''),
            Year=record.get('publicationYear'),
            Volume=record.get('volume'),
            Number=record.get('issue'),
            Pages=f"{record.get('startPage')}-{record.get('endPage')}",
            DOI=record.get('doi'),
        )
    return None

if __name__ == "__main__":
    # 示例：搜索文档
    document_title = 'Application of chaotic systems reduced-order observer synchronization based on DNA strand displacement in information encryption of IoT'
    publication_title = 'IEEE Internet of Things Journal'
    # ieee_search(document_title, publication_title)
    print(ieee_get_best_match(document_title, publication_title))
