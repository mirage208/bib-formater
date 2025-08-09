from .article_info import NormalArticleFields
from .ieee import ieee_search, ieee_get_best_match
from .elsever import elsever_get_best_match
from .publisher import find_publisher

def complete_article_info(article: NormalArticleFields) -> NormalArticleFields:
    """补全文献的 BibTeX 信息"""
    if article.Year and article.Volume and article.Number and article.Pages and article.DOI:
        return article

    publisher = find_publisher(article.Journal)
    if publisher == 'IEEE':
        best_match = ieee_get_best_match(article.Title, article.Journal) or article
    elif publisher == 'Elsevier':
        best_match = elsever_get_best_match(article.Title, article.Journal) or article
    # TODO: Add more publishers and their search methods
    else:
        best_match = article

    print(f"Article: {article.Title}")
    print(f"├-> Author: {best_match.Author}")
    print(f"├-> Journal: {best_match.Journal}")
    print(f"└-> DOI: {best_match.DOI}")
    print("-" * 50)

    # spider获取的信息可能未做转义，优先使用原信息，只补全缺失部分
    if not article.Year:
        article.Year = best_match.Year
    if not article.Volume:
        article.Volume = best_match.Volume
    if not article.Number:
        article.Number = best_match.Number
    if not article.Pages:
        article.Pages = best_match.Pages
    if not article.DOI:
        article.DOI = best_match.DOI
    return article
