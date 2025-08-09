from dataclasses import dataclass
from typing import List, Dict
from bibtexparser.model import Field

from .publisher import find_publisher

@dataclass
class NormalArticleFields:
    Author: str
    Title: str
    Journal: str
    Year: str
    Volume: str
    Number: str
    Pages: str
    DOI: str

    @classmethod
    def from_bibtex_dict(cls, data: Dict[str, Field]) -> 'NormalArticleFields':
        return cls(
            Author=data.get('author', Field('author', '')).value,
            Title=data.get('title', Field('title', '')).value,
            Journal=data.get('journal', Field('journal', '')).value,
            Year=data.get('year', Field('year', '')).value,
            Volume=data.get('volume', Field('volume', '')).value,
            Number=data.get('number', Field('number', '')).value,
            Pages=data.get('pages', Field('pages', '')).value,
            DOI=data.get('doi', Field('doi', '')).value,
        )
    
    def to_bibtex_dict(self) -> Dict[str, Field]:
        """将 NormalArticleBib 对象转换为 BibTeX 字典格式"""
        return {
            'author': Field('author', self.Author),
            'title': Field('title', self.Title),
            'journal': Field('journal', self.Journal),
            'year': Field('year', self.Year),
            'volume': Field('volume', self.Volume),
            'number': Field('number', self.Number),
            'pages': Field('pages', self.Pages),
            'doi': Field('doi', self.DOI),
        }
    