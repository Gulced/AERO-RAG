"""PDF sayfalarını yerel PNG olarak hazırlar; görsel model çalıştırmaz."""
import hashlib
from pathlib import Path
import pymupdf

def export_page(pdf_path,page_number,output_path,document_id,printed_page=None,visual_kind='inceleme_gerekli'):
    pdf_path=Path(pdf_path);output_path=Path(output_path)
    if not isinstance(page_number,int) or page_number<1: raise ValueError('Geçersiz fiziksel sayfa')
    with pymupdf.open(pdf_path) as doc:
        if page_number>len(doc): raise ValueError('Sayfa PDF dışında')
        page=doc[page_number-1];pix=page.get_pixmap(matrix=pymupdf.Matrix(1.5,1.5),alpha=False)
        output_path.parent.mkdir(parents=True,exist_ok=True);pix.save(output_path)
        return {'document_id':document_id,'source_filename':pdf_path.name,'source_sha256':hashlib.sha256(pdf_path.read_bytes()).hexdigest(),'pdf_page':page_number,'printed_page':printed_page,'image_filename':output_path.name,'image_sha256':hashlib.sha256(output_path.read_bytes()).hexdigest(),'text_characters':len(page.get_text()),'embedded_images':len(page.get_images(full=True)),'drawing_count':len(page.get_drawings()),'visual_kind':visual_kind,'visual_analysis':'not_performed','selection_basis':'manuel görsel inceleme' if visual_kind!='inceleme_gerekli' else 'otomatik inceleme adayı'}

def list_visual_candidates(pdf_path,document_id):
    """Başlık ve sayfa nesnelerinden aday bulur; gerçek görsel türü iddia etmez."""
    import re
    pdf_path=Path(pdf_path);digest=hashlib.sha256(pdf_path.read_bytes()).hexdigest();out=[]
    with pymupdf.open(pdf_path) as doc:
        for i,page in enumerate(doc):
            text=page.get_text();titles=re.findall(r'(?im)^\s*(Figure|Table)\s+([A-Z0-9][\w.-]*)',text)
            images=len(page.get_images(full=True));drawings=len(page.get_drawings())
            if titles or images:
                out.append({'document_id':document_id,'source_filename':pdf_path.name,'source_sha256':digest,'pdf_page':i+1,'heading_candidates':[{'kind':kind,'number':number} for kind,number in titles],'embedded_images':images,'drawing_count':drawings,'verified_visual_type':None,'visual_analysis':'not_performed','note':'Otomatik aday; içindekiler ve atıflar yanlış pozitif olabilir.'})
    return out
