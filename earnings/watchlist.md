# 워치리스트 — 2026-Q1 (섹터)

> 분기별 in-place 갱신. 메타데이터 헤더 [섹터] 필드와 정확 일치 필요.
>
> **그룹 구조 (2026-11-14 변경)**: 섹터는 산업 대분류 7개(테크 / 산업재 / 모빌리티·에너지전환 / 소재 / 금융 / 헬스케어 / 소비재)에 속한다. **섹터 T1**은 BT가 더 집중해서 볼 섹터를 필요할 때 옮겨 두는 칸이다 — T1으로 옮긴 섹터는 `[대분류]` 표시를 붙여 원래 대분류를 남긴다. (이전: T1 주도 / T2 후보 / T3 트래킹 우선순위)
> **대분류끼리 합산·델타 비교는 하지 않는다** — 대분류마다 사이클이 겹치지 않는다. 델타 판정은 섹터 리뷰(섹터·서브섹터) 단위까지만.
> 명칭: "섹터 T1"은 이슈 워치리스트의 T1과 구분해 부른다.
>
> **종목 정렬 룰 (2026-11-01 변경)**: 각 섹터 내 종목은 **서브섹터(세부 테마) 순** — 아래 "섹터 리뷰 단위" 표의 서브섹터 순서, 각 서브섹터 안에서는 핵심 → 확장 순. 대시보드 섹터 카드도 같은 순서로 서브섹터별 구분 표시. (이전: 실적 발표일 순)
> 섹터 안에 한국 + 글로벌 피어 통합 운영 (예: 전력 인프라 = 한국 3사 + 글로벌 6사).
> **개별주 카드** (2026-11-16): 섹터로 묶을 성장 피어가 없는 단독 성장주는 각 대분류 안의 `개별주` 카드에 둔다 (지금: 소비재 — 삼양식품). 종목마다 `industry=` 로 산업기초 연결. 섹터 리뷰 대상 아님 (서브섹터 표에 넣지 않음) — 실적 리뷰 단독 판정. 다른 대분류에 개별주가 생기면 그 대분류에 `- **개별주** (…)` 줄을 추가
> **테마 리뷰 칸 제외** (2026-11-23 BT — 시장 전체 테마 종료, 파일은 보존하고 대시보드에서만 숨김. 새 테마는 이 줄에 없으면 자동 표시): K조선_미해군-LNG, 에이전트AI, 원전, 피지컬AI, ESS
> **2026-11-23 추가 섹터**: IT 하드웨어, 자동차, 정유·화학, 철강·비철, 금융 + 2순위 운송, 건설·건설기계, 통신, 여행·레저·유통, 바이오(실적형 — CDMO·바이오시밀러·상업화 신약만, 파이프라인형 제외) (4Q26부터 리뷰). 대분류 소재·금융·헬스케어 신설. 종목 구성은 2026-11-24 종목 셋팅에서 한국·해외 확정. 4Q26 전까지 산업기초·기업개요만 채운다. 리뷰 깊이는 호출로 정한다 — 리포트 첨부 = 풀, 첨부 없음 = 숫자 중심, "델타만 봐줘" = 델타 체크 (실적 리뷰 스킬 "리뷰 깊이 3단계")
> **2026-12-09 추가 섹터 (BT)**: 보안, 양자 — AI 보안 테마(`AI보안_테마분석.md`)에서 분리. 보안 = 글로벌 플랫폼 3 + 한국 9(기업 분석 12개 완료), 양자 = 해외 순수주·IBM + 한국 QKD 부품(산업기초만, 기업 분석 미작성). [산업기초] 버튼은 보안_산업기초 / 양자_산업기초로 연결.
> **공시 주기** (2026-11-14): 대시보드 종목 행 "공시 주기" 칸에 분기 / 반기 / 연간 표시. 아래 두 줄에 없는 종목은 분기. 반기·연간 종목은 1·3분기(연간은 1~3분기)에 그 분기 리뷰가 없으니 섹터 리뷰 전에 확인
> **연간 공시 종목** (손익이 연간에만 — Q4 리뷰): 
> **반기 공시 종목** (손익이 나온 분기에만 리뷰 — 1H→Q2, 2H→Q4. 1·3분기 대시보드는 직전 반기 리뷰에 그 분기 업데이트가 덧붙었을 때(`> 분기 업데이트: 3Q26` 줄)만 "실적 리뷰(2Q)"로 표시, 아니면 비활성): 양쯔장조선, Seatrium, BAE Systems, Thales, UBTech

---

## 섹터 리뷰 단위 (서브섹터)

> [섹터 리뷰 모드]의 묶음 단위 (2026-11-01 신설). 섹터 리뷰는 서브섹터별 파일 하나에 분기마다 누적.
> 핵심 = 기본 묶음, 확장 = BT가 지시할 때 추가로 엮는 종목. 실적 리뷰 메타데이터 [서브섹터] 필드와 정확히 일치.
> 대시보드 카드 위치(섹터 T1·대분류)와 별개 — 예: Nvidia는 카드는 미국 빅테크·반도체 두 곳(2026-11-16, 두산에너빌리티와 같은 방식), 섹터 리뷰는 반도체 로직·CPU.
> 파일: `earnings\sector-review\{서브섹터}_섹터리뷰.md`
> **합산 제외 핵심 종목 (2026-11-14)**: 로봇 부품의 Sanhua·Tuopu는 핵심 부품 기업 위치를 유지하되, 로봇 매출이 미분리·미미해 섹터 델타 합산에서는 제외한다 (개별 리뷰·숫자 표는 계속).
> **원전 글로벌 편입 (2026-11-14)**: SMR·차세대 원자로(NuScale·Oklo·X-energy)는 적자 개발사라 섹터 델타 합산에서 제외 — 인허가·수주 마일스톤과 현금 소진을 추적. Mitsubishi Heavy는 원자력 부문만 추출. GE Vernova(GE-히타치 SMR)는 전력 인프라 '발전'에서 교차 참조. **Westinghouse는 상장 시 원전 기자재 글로벌 핵심으로 편입** (2026-07-31 S-1 비공개 제출, 공모 미확정) — 그전까지는 Cameco(지분 49%)로 간접 추적.
> **엔터 확장 (2026-11-15)**: 기획사 4사 / 팬덤 플랫폼 디어유(버블 구독·중국 QQ뮤직) / 음원 글로벌 UMG·Spotify·TME(스트리밍 단가·중국) / 공연 글로벌 Live Nation(공연 사이클). TME는 2026년부터 가입자·SVIP 수 미공시라 정성 코멘트로 추적.
> 트래킹 피어 = 개별 리뷰 없이 섹터 리뷰 안 숫자 표로만 따라가는 비교 대상 (셀사이드 없음, 합산 제외). 글로벌 편입 종목(숫자 중심 리뷰 작성)은 핵심·확장 열에 넣는다 — 섹터 리뷰 스킬 "글로벌 피어 편입 원칙" (2026-11-14)

| 섹터 | 서브섹터 | 핵심 | 확장 | 트래킹 피어 |
|---|---|---|---|---|
| 미국 빅테크 | 하이퍼스케일러 | Microsoft, Alphabet, Amazon, Meta | SpaceX | - |
| 미국 빅테크 | 소비자·모빌리티 | Apple, Tesla | SpaceX | - |
| 반도체 | 메모리 | SK하이닉스, 삼성전자, Micron | SanDisk, Western Digital, Seagate | - |
| 반도체 | 로직·CPU | Nvidia, AMD | Intel, ARM | - |
| 반도체 | 파운드리 | TSMC | - | - |
| 반도체 | 커스텀 ASIC | Broadcom, Marvell | - | - |
| 반도체 | 반도체 | SK하이닉스, 삼성전자, Micron, SanDisk, Western Digital, Seagate, Nvidia, AMD, Intel, ARM, TSMC, Broadcom, Marvell | - | - |
| IT 하드웨어 | 전자부품·기판 | 삼성전기, LG이노텍, 이수페타시스, 대덕전자, 심텍 | - | - |
| IT 하드웨어 | 세트·디스플레이 | LG전자, LG디스플레이 | - | - |
| IT 하드웨어 | IT 하드웨어 | 삼성전기, LG이노텍, 이수페타시스, 대덕전자, 심텍, LG전자, LG디스플레이 | - | - |
| 보안 | 보안 플랫폼 | Palo Alto Networks, CrowdStrike, Cloudflare | - | - |
| 보안 | 국내 보안 솔루션 | 안랩, 지니언스, 엑스게이트 | - | - |
| 보안 | 인증·PKI·보안칩 | 한국정보인증, 한국전자인증, 드림시큐리티, 아이씨티케이 | - | - |
| 보안 | IT서비스·SI | LG CNS, 삼성SDS | - | - |
| 보안 | 보안 | Palo Alto Networks, CrowdStrike, Cloudflare, 안랩, 지니언스, 엑스게이트, 한국정보인증, 한국전자인증, 드림시큐리티, 아이씨티케이, LG CNS, 삼성SDS | - | - |
| 양자 | 양자컴퓨팅 | IonQ, Quantinuum, D-Wave, Rigetti, Infleqtion | IBM | - |
| 양자 | 양자통신 부품 | 우리로, 코위버 | - | - |
| 양자 | 양자 | IonQ, Quantinuum, D-Wave, Rigetti, Infleqtion, 우리로, 코위버 | IBM | - |
| 전력 인프라 | 송변전 | 효성중공업, HD현대일렉트릭, Hitachi Energy | - | - |
| 전력 인프라 | 배전·DC 전력관리 | Schneider Electric, Eaton, Vertiv | ABB, LS일렉트릭 | - |
| 전력 인프라 | 발전 | GE Vernova, Siemens Energy, 두산에너빌리티 | - | - |
| 전력 인프라 | 전력 인프라 | GE Vernova, Siemens Energy, Hitachi Energy, Schneider Electric, ABB, Eaton, Vertiv, 효성중공업, HD현대일렉트릭, LS일렉트릭, 두산에너빌리티 | - | - |
| 배터리 | 배터리 셀 | LG에너지솔루션, 삼성SDI, CATL, Panasonic Energy | SK온 | - |
| 배터리 | 양극재 | 에코프로비엠, 포스코퓨처엠, 엘앤에프, Ronbay, Easpring | - | - |
| 배터리 | 배터리 | LG에너지솔루션, 삼성SDI, CATL, Panasonic Energy, 에코프로비엠, 포스코퓨처엠, 엘앤에프, Ronbay, Easpring | SK온 | - |
| 조선 | 상선·해양 | 한화오션, HD현대중공업, 삼성중공업, 중국선박공업, 양쯔장조선 | Seatrium | - |
| 조선 | 함정·특수선 | HII, TKMS, Fincantieri | 한화오션, HD현대중공업 | General Dynamics(Marine Systems 부문) |
| 조선 | 조선 | 한화오션, HD현대중공업, 삼성중공업, 중국선박공업, 양쯔장조선, Seatrium, HII, Fincantieri, TKMS | - | General Dynamics(Marine Systems 부문) |
| 방산 | 지상장비 | 한화에어로스페이스, 현대로템, Rheinmetall | General Dynamics, BAE Systems | - |
| 방산 | 방공·미사일 | LIG D&A, RTX | Aselsan | - |
| 방산 | 항공 | 한국항공우주, Lockheed Martin | Leonardo, Saab | - |
| 방산 | 방산전자 | 한화시스템, Thales | Elbit Systems | - |
| 방산 | 방산 | 한화에어로스페이스, 현대로템, Rheinmetall, General Dynamics, BAE Systems, LIG D&A, RTX, Aselsan, 한국항공우주, Lockheed Martin, Leonardo, Saab, 한화시스템, Thales, Elbit Systems | - | - |
| 원전 | 원전 연료 글로벌 | Cameco, Centrus | - | - |
| 원전 | 원전 설계 | 한전기술 | - | - |
| 원전 | 원전 기자재 | 두산에너빌리티 | - | - |
| 원전 | 원전 기자재 글로벌 | BWXT, Mitsubishi Heavy(원자력 부문) | - | - |
| 원전 | SMR·차세대 원자로 | NuScale, Oklo, X-energy | - | - |
| 원전 | 원전 시공 | 현대건설 | 대우건설 | - |
| 원전 | 원전 정비 | 한전KPS | - | - |
| 원전 | 원전 운영 | 한국전력, Constellation | Vistra | - |
| 원전 | 원전 | 두산에너빌리티, BWXT, Mitsubishi Heavy(원자력 부문), 한전기술, 현대건설, 한전KPS, Cameco, Centrus, 한국전력, Constellation | 대우건설, Vistra | NuScale, Oklo, X-energy |
| 자동차 | 완성차 | 현대차, 기아 | - | - |
| 자동차 | 부품 | 현대모비스, HL만도, 한온시스템, 현대위아 | - | - |
| 자동차 | 자동차 | 현대차, 기아, 현대모비스, HL만도, 한온시스템, 현대위아 | - | - |
| 로봇 | 휴머노이드 완성체 | 현대차, 레인보우로보틱스, Unitree, UBTech | Tesla | - |
| 로봇 | 로봇 부품 | Sanhua, Tuopu, 현대모비스 | Leaderdrive, 로보티즈 | 에스비비테크 |
| 로봇 | 산업·물류 자동화 | 두산로보틱스, 현대오토에버, Symbotic | - | Teradyne(Universal Robots 부문) |
| 로봇 | 로봇 | 현대차, 레인보우로보틱스, Unitree, UBTech, 현대모비스, Leaderdrive, 로보티즈, 두산로보틱스, 현대오토에버, Symbotic | Tesla, Sanhua, Tuopu | 에스비비테크, Teradyne |
| 뷰티 | 브랜드사 | 에이피알, 달바글로벌, 아모레퍼시픽 | - | - |
| 뷰티 | ODM | 코스맥스, 한국콜마, 코스메카코리아 | - | - |
| 뷰티 | 유통 | 실리콘투 | - | - |
| 뷰티 | 미용의료 | 파마리서치, 클래시스, 엘앤씨바이오, 휴젤 | - | - |
| 뷰티 | 뷰티 | 에이피알, 달바글로벌, 아모레퍼시픽, 코스맥스, 한국콜마, 코스메카코리아, 실리콘투, 파마리서치, 클래시스, 엘앤씨바이오, 휴젤 | - | - |
| 엔터 | 기획사 | 하이브, JYP, 에스엠, 와이지엔터 | - | - |
| 엔터 | 팬덤 플랫폼 | 디어유 | - | - |
| 엔터 | 음원 글로벌 | Universal Music, Spotify, Tencent Music | - | - |
| 엔터 | 공연 글로벌 | Live Nation | - | - |
| 엔터 | 엔터 | 하이브, JYP, 에스엠, 와이지엔터, 디어유, Universal Music, Spotify, Tencent Music, Live Nation | - | - |
| 정유·화학 | 정유 | SK이노베이션(석유 부문), S-Oil | - | - |
| 정유·화학 | 화학 | LG화학(석유화학 부문), 롯데케미칼, 금호석유화학, 한화솔루션(케미칼 부문) | - | - |
| 정유·화학 | 정유·화학 | SK이노베이션(석유 부문), S-Oil, LG화학(석유화학 부문), 롯데케미칼, 금호석유화학, 한화솔루션(케미칼 부문) | - | - |
| 철강·비철 | 철강 | POSCO홀딩스(철강 부문), 현대제철 | - | - |
| 철강·비철 | 비철 | 고려아연, 풍산 | - | - |
| 철강·비철 | 철강·비철 | POSCO홀딩스(철강 부문), 현대제철, 고려아연, 풍산 | - | - |
| 금융 | 은행 | KB금융, 신한지주, 하나금융지주, 우리금융지주, 기업은행 | - | - |
| 금융 | 증권 | 미래에셋증권, 한국금융지주, 키움증권, 삼성증권, NH투자증권 | - | - |
| 금융 | 보험 | 삼성화재, 삼성생명, DB손해보험 | - | - |
| 금융 | 금융 | KB금융, 신한지주, 하나금융지주, 우리금융지주, 기업은행, 미래에셋증권, 한국금융지주, 키움증권, 삼성증권, NH투자증권, 삼성화재, 삼성생명, DB손해보험 | - | - |
| 운송 | 해운 | HMM, 팬오션 | - | - |
| 운송 | 항공 | 대한항공, 제주항공 | - | - |
| 운송 | 물류 | CJ대한통운 | - | - |
| 운송 | 운송 | HMM, 팬오션, 대한항공, 제주항공, CJ대한통운 | - | - |
| 건설·건설기계 | 건설 | 삼성물산(건설 부문), 현대건설, GS건설, DL이앤씨, 대우건설, HDC현대산업개발 | - | - |
| 건설·건설기계 | 건설기계 | HD건설기계, 두산밥캣 | - | - |
| 건설·건설기계 | 건설·건설기계 | 삼성물산(건설 부문), 현대건설, GS건설, DL이앤씨, 대우건설, HDC현대산업개발, HD건설기계, 두산밥캣 | - | - |
| 통신 | 통신 | SK텔레콤, KT, LG유플러스 | - | - |
| 여행·레저·유통 | 면세·카지노·여행 | 호텔신라, 파라다이스, GKL, 강원랜드, 하나투어 | - | - |
| 여행·레저·유통 | 유통 | 이마트, BGF리테일, GS리테일, 롯데쇼핑, 현대백화점 | - | - |
| 여행·레저·유통 | 여행·레저·유통 | 호텔신라, 파라다이스, GKL, 강원랜드, 하나투어, 이마트, BGF리테일, GS리테일, 롯데쇼핑, 현대백화점 | - | - |
| 바이오 | 바이오 | 삼성바이오로직스, 셀트리온, SK바이오팜, 유한양행 | - | - |

---

## 섹터 T1 — 집중 (BT가 필요할 때 배치)

(현재 없음 — 집중해서 볼 섹터를 여기로 옮기고 `[대분류]` 표시를 붙인다)

## 대분류: 테크

- **미국 빅테크** (Microsoft(MSFT, industry=클라우드), Alphabet(GOOGL, industry=광고|클라우드), Amazon(AMZN, industry=이커머스|클라우드), Meta(META, industry=광고), SpaceX(SPCX, industry=클라우드|우주|통신), Apple(AAPL, industry=소비자 전자제품), Tesla(TSLA, industry=자동차|자율주행), Nvidia(NVDA, industry=반도체))
- **반도체** (SK하이닉스, 삼성전자, Micron(MU), SanDisk(SNDK), Western Digital(WDC), Seagate(STX), Nvidia(NVDA), AMD(AMD), Intel(INTC), ARM(ARM), TSMC(TSM), Broadcom(AVGO), Marvell(MRVL))
- **IT 하드웨어** (삼성전기, LG이노텍, 이수페타시스, 대덕전자, 심텍, LG전자, LG디스플레이)
- **통신** (SK텔레콤, KT, LG유플러스)
- **보안** (Palo Alto Networks(PANW), CrowdStrike(CRWD), Cloudflare(NET), 안랩, 지니언스, 엑스게이트, 한국정보인증, 한국전자인증, 드림시큐리티, 아이씨티케이, LG CNS(industry=보안|클라우드), 삼성SDS(industry=보안|클라우드))
- **양자** (IonQ(IONQ), Quantinuum(QNT), D-Wave(QBTS), Rigetti(RGTI), Infleqtion(INFQ), IBM(IBM, industry=양자), 우리로, 코위버)

## 대분류: 산업재

- **전력 인프라** (효성중공업, HD현대일렉트릭, Hitachi Energy(HE), LS일렉트릭, Schneider Electric(SU), Eaton(ETN), ABB(ABB), GE Vernova(GEV), Siemens Energy(ENR), Vertiv(VRT), 두산에너빌리티(label=발전 파트))
- **원전** (Cameco(CCJ), Centrus(LEU), 한전기술, 두산에너빌리티, BWXT(BWXT), Mitsubishi Heavy(7011.T), NuScale(SMR), Oklo(OKLO), X-energy(XE), 현대건설, 대우건설, 한전KPS, 한국전력, Constellation(CEG), Vistra(VST))
- **조선** (한화오션, HD현대중공업, 삼성중공업, 중국선박공업(600150.SS), 양쯔장조선(BS6.SI), Seatrium(5E2.SI), HII(HII), Fincantieri(FCT.MI), TKMS(TKMS.DE))
- **방산** (한화에어로스페이스, 현대로템, Rheinmetall(RHM), General Dynamics(GD), BAE Systems(BAE), LIG D&A, RTX(RTX), Aselsan(ASELS), 한국항공우주, Lockheed Martin(LMT), Leonardo(LDO), Saab(SAAB), 한화시스템, Thales(HO), Elbit Systems(ESLT))
- **운송** (HMM, 팬오션, 대한항공, 제주항공, CJ대한통운)
- **건설·건설기계** (삼성물산(label=건설 부문), 현대건설, GS건설, DL이앤씨, 대우건설, HDC현대산업개발, HD건설기계, 두산밥캣)

## 대분류: 모빌리티·에너지전환

- **자동차** (현대차, 기아, 현대모비스, HL만도, 한온시스템, 현대위아)
- **배터리** (LG에너지솔루션, 삼성SDI, SK온, 에코프로비엠, 포스코퓨처엠, 엘앤에프, CATL(300750.SZ), Panasonic Energy(6752.T), Ronbay(688005.SS), Easpring(300073.SZ))
- **로봇** (현대차, 레인보우로보틱스, Unitree(688836.SS), UBTech(9880.HK), Sanhua(002050.SZ), Tuopu(601689.SS), 현대모비스, Leaderdrive(688017.SS), 로보티즈, 에스비비테크, 두산로보틱스, 현대오토에버, Symbotic(SYM), Teradyne(TER))

## 대분류: 소재

- **정유·화학** (SK이노베이션(label=석유 부문), S-Oil, LG화학(label=석유화학 부문), 롯데케미칼, 금호석유화학, 한화솔루션(label=케미칼 부문))
- **철강·비철** (POSCO홀딩스(label=철강 부문), 현대제철, 고려아연, 풍산)

## 대분류: 금융

- **금융** (KB금융, 신한지주, 하나금융지주, 우리금융지주, 기업은행, 미래에셋증권, 한국금융지주, 키움증권, 삼성증권, NH투자증권, 삼성화재, 삼성생명, DB손해보험)

## 대분류: 헬스케어

- **바이오** (삼성바이오로직스, 셀트리온, SK바이오팜, 유한양행)

## 대분류: 소비재

- **뷰티** (에이피알, 달바글로벌, 아모레퍼시픽, 코스맥스, 한국콜마, 코스메카코리아, 실리콘투, 파마리서치, 클래시스, 엘앤씨바이오, 휴젤)
- **엔터** (하이브, JYP, 에스엠, 와이지엔터, 디어유, Universal Music(UMG), Spotify(SPOT), Tencent Music(TME), Live Nation(LYV))
- **여행·레저·유통** (호텔신라, 파라다이스, GKL, 강원랜드, 하나투어, 이마트, BGF리테일, GS리테일, 롯데쇼핑, 현대백화점)
- **개별주** (삼양식품(industry=음식료))

---
