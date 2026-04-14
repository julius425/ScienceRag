from datetime import datetime

import mongoengine as me


class ChunkDocument(me.EmbeddedDocument):
    chunk_index = me.IntField(required=True)
    text = me.StringField(required=True)
    page_number = me.IntField()
    token_count = me.IntField()
    qdrant_point_id = me.StringField()

    meta = {"allow_inheritance": False}


class PaperDocument(me.Document):
    paper_id = me.StringField(required=True, unique=True)
    title = me.StringField(required=True)
    raw_text = me.StringField()
    chunks = me.EmbeddedDocumentListField(ChunkDocument)
    page_count = me.IntField()
    ingested_at = me.DateTimeField(default=datetime.utcnow)

    meta = {
        "collection": "papers",
        "indexes": [
            "paper_id",
            {"fields": ["$title", "$raw_text"], "default_language": "english"},
        ],
        "allow_inheritance": False,
    }
