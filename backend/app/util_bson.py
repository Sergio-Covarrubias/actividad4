from bson import ObjectId
from bson.errors import InvalidId


def oid(s: str) -> ObjectId:
    try:
        return ObjectId(s)
    except InvalidId as e:
        raise ValueError("Identificador inválido") from e


def str_id(doc: dict) -> dict:
    out = {**doc}
    if "_id" in out:
        out["id"] = str(out.pop("_id"))
    return out
