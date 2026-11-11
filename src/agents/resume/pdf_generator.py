import os
from typing import List

class SimpleATSPDF:
    """
    Lightweight, dependency-free ATS-friendly PDF 1.4 generator.
    Produces valid standard PostScript Type1 text streams.
    """
    def __init__(self):
        pass

    def generate_pdf(self, title: str, sections: List[dict], output_path: str):
        os.makedirs(os.path.dirname(output_path), exist_ok=True)

        lines_to_draw = []
        # Header
        lines_to_draw.append(("/F1", 16, title))
        
        for sec in sections:
            header = sec.get("header")
            if header:
                lines_to_draw.append(("/F1", 12, f"--- {header.upper()} ---"))
            items = sec.get("items", [])
            for item in items:
                lines_to_draw.append(("/F2", 9, f"• {item}"))

        # Build PostScript stream content
        stream_cmds = ["BT"]
        # Start position: x=50, y=750
        y_pos = 750
        stream_cmds.append(f"50 {y_pos} Td")
        current_font = None

        for font, size, text in lines_to_draw:
            # Sanitize text for PDF string literals
            clean_text = text.replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")
            # Truncate overly long lines to fit standard letter width
            if len(clean_text) > 95:
                clean_text = clean_text[:92] + "..."
            stream_cmds.append(f"{font} {size} Tf")
            stream_cmds.append(f"({clean_text}) Tj")
            stream_cmds.append("0 -15 Td")
            y_pos -= 15
            if y_pos < 50:
                break # 1 page boundary

        stream_cmds.append("ET")
        stream_data = "\n".join(stream_cmds).encode("latin-1", errors="replace")
        stream_len = len(stream_data)

        # PDF structure
        header = b"%PDF-1.4\n"
        obj1 = b"1 0 obj << /Type /Catalog /Pages 2 0 R >> endobj\n"
        obj2 = b"2 0 obj << /Type /Pages /Kids [3 0 R] /Count 1 >> endobj\n"
        obj3 = b"3 0 obj << /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] /Resources << /Font << /F1 4 0 R /F2 5 0 R >> >> /Contents 6 0 R >> endobj\n"
        obj4 = b"4 0 obj << /Type /Font /Subtype /Type1 /BaseFont /Helvetica-Bold >> endobj\n"
        obj5 = b"5 0 obj << /Type /Font /Subtype /Type1 /BaseFont /Helvetica >> endobj\n"
        obj6_header = f"6 0 obj << /Length {stream_len} >> stream\n".encode("latin-1")
        obj6_footer = b"\nendstream\nendobj\n"

        body = header + obj1 + obj2 + obj3 + obj4 + obj5 + obj6_header + stream_data + obj6_footer

        # Calculate xref offsets
        offsets = [
            0,
            len(header),
            len(header) + len(obj1),
            len(header) + len(obj1) + len(obj2),
            len(header) + len(obj1) + len(obj2) + len(obj3),
            len(header) + len(obj1) + len(obj2) + len(obj3) + len(obj4),
            len(header) + len(obj1) + len(obj2) + len(obj3) + len(obj4) + len(obj5)
        ]

        xref = b"xref\n0 7\n0000000000 65535 f \n"
        for off in offsets[1:]:
            xref += f"{off:010d} 00000 n \n".encode("latin-1")

        trailer = f"trailer << /Size 7 /Root 1 0 R >>\nstartxref\n{len(body)}\n%%EOF\n".encode("latin-1")

        with open(output_path, "wb") as f:
            f.write(body + xref + trailer)

        return output_path
