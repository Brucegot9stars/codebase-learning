def write_preview(message, output_dir):
    return {"status": "previewed", "message": message}


def write_audit(message, output_dir):
    if not message.strip():
        raise ValueError("audit message is empty")
    receipt = output_dir / "receipt.txt"
    receipt.write_text(message, encoding="utf-8")
    return {"status": "audited", "receipt": receipt.name}
