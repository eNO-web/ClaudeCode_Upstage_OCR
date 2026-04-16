# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

---

## 프로젝트 개요

영수증(JPG/PNG/PDF)을 업로드하면 **Upstage Vision LLM**이 자동으로 내용을 파싱·구조화하여 지출 데이터를 생성하는 경량 웹 앱입니다. DB 없이 JSON 파일로 데이터를 저장합니다.

---

## 명령어

### 백엔드 (Python FastAPI)

```bash
# 가상환경 생성 및 패키지 설치
cd backend
python -m venv venv
source venv/Scripts/activate   # Windows
pip install -r requirements.txt

# 개발 서버 실행
uvicorn main:app --reload --host 0.0.0.0 --port 8000

# Swagger UI 확인
# http://localhost:8000/docs
```

### 프론트엔드 (React + Vite)

```bash
cd frontend
npm install
npm run dev      # 개발 서버 (http://localhost:5173)
npm run build    # 프로덕션 빌드
npm run preview  # 빌드 결과 미리보기
```

---

## 디렉토리 구조

```
receipt-tracker/
├── frontend/
│     ├── src/
│     │     ├── pages/          # Dashboard.jsx, UploadPage.jsx, ExpenseDetail.jsx
│     │     ├── components/     # DropZone, ParsePreview, ExpenseCard, SummaryCard 등
│     │     └── api/axios.js    # Axios 인스턴스 (VITE_API_BASE_URL 기반)
│     ├── vite.config.js
│     └── package.json
├── backend/
│     ├── main.py               # FastAPI 앱 진입점, CORS 설정, 라우터 등록
│     ├── routers/
│     │     ├── upload.py       # POST /api/upload
│     │     ├── expenses.py     # GET/DELETE/PUT /api/expenses
│     │     └── summary.py      # GET /api/summary
│     ├── services/
│     │     ├── ocr_service.py      # LangChain + Upstage Vision LLM 연동
│     │     └── storage_service.py  # expenses.json 읽기/쓰기 (load/save/append)
│     ├── data/expenses.json    # 지출 데이터 누적 저장 (JSON 배열)
│     └── requirements.txt
├── vercel.json                 # Vercel 빌드·라우팅 설정
└── .env                        # 로컬 환경변수 (gitignore 필수)
```

---

## 아키텍처 핵심

### 데이터 흐름

1. **업로드**: 브라우저 → `POST /api/upload` (multipart/form-data)
2. **OCR**: `ocr_service.py` → 이미지를 Base64 변환 → LangChain Chain → `ChatUpstage` Vision LLM 호출 → JSON 구조화
3. **저장**: 서버의 `expenses.json`에 append + 클라이언트 `localStorage` 병행 저장
4. **조회**: `GET /api/expenses?from=&to=` → JSON 파일 읽기 → 필터링 후 반환

### LangChain OCR 파이프라인

- `ChatUpstage` 모델: `document-digitization-vision`
- 시스템 프롬프트로 JSON 스키마를 명시하여 `JsonOutputParser`로 파싱
- PDF 입력 시 `pdf2image`로 이미지 변환 후 처리

### Vercel 서버리스 파일 시스템 주의

Vercel 서버리스는 파일 시스템이 비지속적입니다. `VERCEL=1` 환경변수가 설정되면 `DATA_FILE_PATH`를 `/tmp/expenses.json`으로 자동 전환하고, 클라이언트 `localStorage`를 병행 저장소로 사용합니다.

---

## 환경변수

| 변수명 | 위치 | 설명 |
|--------|------|------|
| `UPSTAGE_API_KEY` | 백엔드 `.env` / Vercel | Upstage API 인증 키 (필수) |
| `VITE_API_BASE_URL` | 프론트엔드 `.env` | 백엔드 API 기본 URL (로컬: `http://localhost:8000`) |
| `DATA_FILE_PATH` | 백엔드 `.env` | expenses.json 경로 (Vercel에서는 `/tmp/expenses.json` 자동 사용) |

---

## 데이터 스키마

```json
{
  "id": "uuid-v4",
  "created_at": "ISO8601",
  "store_name": "string",
  "receipt_date": "YYYY-MM-DD",
  "receipt_time": "HH:MM | null",
  "category": "식료품|외식|교통|쇼핑|의료|기타",
  "items": [{ "name": "", "quantity": 0, "unit_price": 0, "total_price": 0 }],
  "subtotal": 0,
  "discount": 0,
  "tax": 0,
  "total_amount": 0,
  "payment_method": "string | null",
  "raw_image_path": "uploads/..."
}
```

---

## 디자인 시스템

- **컬러**: Primary `indigo-600`, Background `gray-50`, Surface `white`
- **폰트**: Pretendard → Noto Sans KR 순서로 fallback
- **레이아웃**: `max-w-4xl mx-auto`, 모바일-퍼스트 반응형 (`grid-cols-1 sm:grid-cols-2 lg:grid-cols-3`)
- **커스텀 애니메이션**: `slide-up`, `scale-in`, `fade-in` — `tailwind.config.js`의 keyframes에 등록 필요
- **카드**: `rounded-xl border border-gray-200 shadow-sm hover:shadow-md`
- **Toast**: `fixed bottom-4 right-4`, 3초 자동 소멸
