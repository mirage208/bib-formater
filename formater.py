import bibtexparser
from bibtexparser.model import Entry
from bibtexparser.middlewares import BlockMiddleware

from article_spider import complete_article_info
from article_spider.article_info import NormalArticleFields


class CompleteMiddleware(BlockMiddleware):
    def __init__(self):
        super().__init__()

    def transform_entry(self, entry: Entry, *args, **kwargs):
        normal_fields = NormalArticleFields.from_bibtex_dict(entry.fields_dict)
        new_fields = complete_article_info(normal_fields)
        for field in entry.fields:
            entry.pop(field.key, None)
        new_fields_dict = new_fields.to_bibtex_dict()
        for field in new_fields_dict.values():
            entry.set_field(field)
        return entry




library = bibtexparser.parse_file('example.bib', append_middleware=[CompleteMiddleware()])

if len(library.failed_blocks) > 0:
    print("Some blocks failed to parse. Check the entries of `library.failed_blocks`.")
    for block in library.failed_blocks:
        print(block)
else:
    print("All blocks parsed successfully")

bibtexparser.write_file('example_complete.bib', library)
