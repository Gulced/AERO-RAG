"""E5 embedding; tek model örneği ve kontrollü MPS geri dönüşü."""
import numpy as np
import torch
from sentence_transformers import SentenceTransformer
from .config import MODEL, BATCH_SIZE, EMBEDDING_DIM

class Embedder:
    def __init__(self, model_name=MODEL, device=None, batch_size=BATCH_SIZE):
        if device not in (None, 'cpu', 'mps') or batch_size < 1: raise ValueError('Geçersiz embedding yapılandırması')
        self.batch_size=batch_size
        self.device=device or ('mps' if torch.backends.mps.is_available() else 'cpu')
        try:
            self.model=SentenceTransformer(model_name, device=self.device, trust_remote_code=False, local_files_only=True)
        except (RuntimeError, NotImplementedError) as exc:
            if self.device != 'mps': raise
            print(f'MPS model yükleme hatası; CPU kullanılıyor: {exc}')
            self.device='cpu'
            self.model=SentenceTransformer(model_name, device='cpu', trust_remote_code=False, local_files_only=True)
        if self.model.get_sentence_embedding_dimension() != EMBEDDING_DIM:
            raise ValueError('Beklenmeyen embedding boyutu')
        self.tokenizer=self.model.tokenizer
        self.max_length=self.model.max_seq_length

    def _encode(self, texts, prefix):
        inputs=[prefix + t for t in texts]
        for text in inputs:
            if len(self.tokenizer(text, add_special_tokens=True, truncation=False)['input_ids']) > self.max_length:
                raise ValueError('Embedding girişi model token sınırını aşıyor')
        try:
            vec=self.model.encode(inputs, batch_size=self.batch_size, normalize_embeddings=True, convert_to_numpy=True, show_progress_bar=False)
        except (RuntimeError, NotImplementedError) as exc:
            if self.device != 'mps': raise
            print(f'MPS embedding hatası; CPU kullanılıyor: {exc}')
            self.device='cpu'; self.model.to('cpu')
            vec=self.model.encode(inputs, batch_size=self.batch_size, normalize_embeddings=True, convert_to_numpy=True, show_progress_bar=False)
        vec=np.asarray(vec)
        if vec.shape != (len(texts), EMBEDDING_DIM) or not np.isfinite(vec).all() or not np.allclose(np.linalg.norm(vec,axis=1),1,atol=1e-4):
            raise ValueError('Geçersiz embedding boyutu veya değerleri')
        return vec
    def passages(self,texts): return self._encode(texts,'passage: ')
    def query(self,text): return self._encode([text],'query: ')[0]
