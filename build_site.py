# -*- coding: utf-8 -*-
"""예산 생활정보 사이트 빌드 진입점.

실제 빌드는 build/ 폴더에서 이뤄집니다.

    python3 build_site.py            # seosancity 템플릿 + 검증 데이터로 index.html 생성
    python3 build/make_data.py       # data.json + 수집 결과 → build/data_yesan.json
    python3 build/make_bus.py        # 버스·정류장 자료 → build/bus_yesan.json
    python3 build/check_local.py     # 로컬 3해상도 점검(콘솔 오류·탭별 카드 수)

옛 build_site.py(당진 템플릿 변환)는 2026-12-05 seosancity 기준으로 교체됐습니다.
"""
import os, runpy

runpy.run_path(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'build', 'build_site.py'),
               run_name='__main__')
