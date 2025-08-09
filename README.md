# Bib Formatter

Bib Formatter 是一个用于自动补全和规范化 BibTeX 文献条目的 Python 工具。它支持从数据库和主流出版商（如 IEEE、Elsevier、Springer、MDPI 等）自动检索文献信息，提升学术写作和文献管理效率。

## 项目结构

```shell
├── formater.py                # 主程序入口
├── article_spider/            # 文献信息爬取与补全模块
│   ├── article_info.py        # 文献字段结构定义
│   ├── publisher.py           # 期刊-出版商识别与数据库管理
│   ├── ieee.py                # IEEE 文献检索
│   ├── elsever.py             # Elsevier 文献检索
│   └── __init__.py            # 补全逻辑入口
├── example.bib                # 待补全的 BibTeX 示例文件
├── example_complete.bib       # 补全后的 BibTeX 文件
├── .publisher_db.sqlite       # 期刊-出版商映射数据库
└── README.md                  # 项目说明文档
```

## 安装依赖

请确保已安装 Python 3.8 及以上版本。

```sh
pip install bibtexparser requests curl_cffi
```

## 使用方法

1. 将待补全的 BibTeX 文件命名为 `example.bib`，放在项目根目录。
2. 运行主程序：

    ```sh
    python3 formater.py
    ```

3. 补全后的 BibTeX 文件将输出为 `example_complete.bib`。

## 示例

输入（`example.bib`）：

```bibtex
@article{sample2024,
  title={A Novel Approach to Data Security in IoT},
  journal={IEEE Internet of Things Journal},
  year={2024}
}
```

输出（`example_complete.bib`）：

```bibtex
@article{sample2024,
  author={John Doe and Jane Smith},
  title={A Novel Approach to Data Security in IoT},
  journal={IEEE Internet of Things Journal},
  year={2024},
  volume={11},
  number={5},
  pages={1234-1245},
  doi={10.1109/JIOT.2024.1234567}
}
```

## 贡献指南

欢迎提交 Issue 或 Pull Request 改进本项目。
