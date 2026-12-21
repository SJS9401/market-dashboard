"""IBD 마켓 스쿨 신호 엔진 (B1~B10 · S1~S14 · CB · RD · RT) — 일봉 [date,o,h,l,c,v] 입력.
나스닥 = 21EMA / 50SMA, 코스피 = 20SMA / 60SMA (BT 한국장 기준선)."""
import json, sys


def sma(a, n):
    o, s = [], 0.0
    for i, v in enumerate(a):
        s += v
        if i >= n: s -= a[i - n]
        o.append(s / n if i >= n - 1 else None)
    return o


def ema(a, n):
    k, e, o = 2 / (n + 1), None, []
    for i, v in enumerate(a):
        e = v if e is None else v * k + e * (1 - k)
        o.append(e if i >= n - 1 else None)
    return o


def signals(R, kr=False):
    n = len(R)
    D = [r[0] for r in R]; O = [r[1] for r in R]; H = [r[2] for r in R]; L = [r[3] for r in R]; C = [r[4] for r in R]; V = [r[5] for r in R]
    M1 = sma(C, 20) if kr else ema(C, 21)
    M2 = sma(C, 60) if kr else sma(C, 50)
    out = []
    add = lambda i, c, t: out.append([D[i], c, t])
    rng = lambda i: (C[i] - L[i]) / (H[i] - L[i]) if H[i] > L[i] else 0.5
    # 상태
    st = 'corr'; bot = 0; rd = -1; ftd = None; rd_start = -1; peak = 0
    b3_done = False; s5_on = False; s5_day = -1; above1 = 0; below1h = 0; b3_day = -1; last_s5 = -1
    b6_done = False; b6_on = False
    dds = []  # (idx, close)
    cb_on = False; last_s2 = -1; pend_rlow = None
    s11 = []  # 하방 반전일 idx
    base = None; b8_piv = None; b8_day = -1; last_base_low = None
    for i in range(1, n):
        c, pc = C[i], C[i - 1]
        ch = c / pc - 1
        volup = V[i] > 0 and V[i - 1] > 0 and V[i] > V[i - 1]
        # ---- 분산일 (B10 · S3 · S4 · S13)
        before = len(dds)
        dds = [(j, dc) for j, dc in dds if i - j <= 25 and c < dc * 1.06]
        newdd = ch <= -0.002 and volup
        if len(dds) < before and not newdd:
            add(i, 'B10', f'분산일 소멸 → {len(dds)}개')
        prev8 = sum(1 for j, _ in dds if i - 1 - j < 8)
        if newdd:
            dds.append((i, c))
            k = len(dds)
            if k == 5: add(i, 'S3', '분산일 5개')
            elif k == 6: add(i, 'S4', f'분산일 {k}개')
            if sum(1 for j, _ in dds if i - j < 8) >= 4 and prev8 < 4: add(i, 'S13', '최근 8일 분산일 4개 이상')
        # ---- B7 매집일
        b7 = ch >= 0.002 and volup and rng(i) >= 0.75
        # ---- 랠리 · FTD (B1 · B2 · S1 · S2 · RD · RT · CB)
        if st != 'corr':
            if not ftd.get('s2') and c < ftd['rlow']:
                add(i, 'S2', '랠리 실패 — 종가가 랠리 저점 아래'); ftd['s2'] = True; last_s2 = i
            if c < ftd['low']:
                add(i, 'S1', 'FTD 저가 아래 마감 → 청산'); st = 'corr'; bot = i; rd = -1
                pend_rlow = None if ftd.get('s2') else ftd['rlow']; ftd = None; cb_on = False
            else:
                peak = max(peak, c)
                if st == 'long' and c / peak - 1 <= -0.08:
                    add(i, 'RT', '고점 −8% 재추적'); st = 'longw'; bot = i; rd = -1
                if not cb_on and M2[i] and c / peak - 1 <= -0.10 and L[i] < M2[i] * 0.95:
                    add(i, 'CB', '서킷 브레이커'); cb_on = True
        if st == 'corr' and pend_rlow is not None and c < pend_rlow and last_s2 != i:
            add(i, 'S2', '랠리 실패 — 종가가 랠리 저점 아래'); last_s2 = i; pend_rlow = None
        if st != 'long':
            if rd >= 0 and c < L[bot]:
                if last_s2 != i: add(i, 'S2', '랠리 실패 — 종가가 랠리 저점 아래'); last_s2 = i
                bot = i; rd = -1
            elif rd < 0 and L[i] < L[bot]:
                bot = i
                if c > pc: rd = i; add(i, 'RD', '랠리 시도 1일차')
            elif rd < 0:
                if c > pc: rd = i; add(i, 'RD', '랠리 시도 1일차')
            else:
                day = i - rd + 1
                if day >= 4 and ch >= 0.0125 and volup:
                    if ftd and st in ('long', 'longw') and i - ftd['rd'] <= 25 and c > ftd['low']:
                        add(i, 'B2', f'추가 FTD +{ch*100:.2f}%')
                    else:
                        add(i, 'B1', f'FTD — 랠리 {day}일차 +{ch*100:.2f}%')
                    ftd = {'i': i, 'low': L[i], 'rd': rd, 'rlow': (ftd['rlow'] if ftd and st in ('long', 'longw') and c > ftd['low'] else L[bot])}; st = 'long'; peak = c; cb_on = False; pend_rlow = None
        elif ftd and i - ftd['rd'] <= 25 and i > ftd['i']:
            day = i - ftd['rd'] + 1
            if ch >= 0.0125 and volup and c > ftd['low']: add(i, 'B2', f'추가 FTD +{ch*100:.2f}%')
        # ---- 이평 1 (B3 · B4 · B5 · S5 · S6 · S7 · S8)
        if M1[i] is not None:
            if L[i] >= M1[i]: above1 += 1
            else: above1 = 0
            if H[i] < M1[i]: below1h += 1
            else: below1h = 0
            if not b3_done and c >= pc and L[i] >= M1[i]:
                add(i, 'B3', '저가가 기준선 위'); b3_done = True; b3_day = i; s5_on = False
            if b3_done and above1 == 5 and c > pc: add(i, 'B4', '기준선 위 5일 + 상승 마감')
            if above1 >= 15 and (above1 - 15) % 5 == 0: add(i, 'B5', f'기준선 위 {above1}일째')
            if c < M1[i] * 0.998 and not s5_on:
                if b3_done and i - b3_day > 30 and last_s5 < b3_day: add(i, 'S6', '늦은 기준선 이탈')
                else: add(i, 'S5', '기준선 이탈')
                s5_on = True; s5_day = i; last_s5 = i; b3_done = False
            if s5_on:
                if below1h == 5 and c < pc: add(i, 'S7', '고가 기준선 아래 5일 + 하락 마감')
                if below1h >= 10 and (below1h - 10) % 5 == 0: add(i, 'S8', f'고가 기준선 아래 {below1h}일')
        # ---- 이평 2 (B6 · S9)
        if M2[i] is not None:
            if not b6_on and c >= pc and L[i] >= M2[i]: add(i, 'B6', '저가가 장기선 위'); b6_on = True
            elif b6_on and c < M2[i]: add(i, 'S9', '장기선 이탈'); b6_on = False
        if b7 and not any(x[0] == D[i] and x[1] in ('B1',) for x in out[-8:]): add(i, 'B7', '매집일')
        # ---- S10 나쁜 이탈
        if ch <= -0.0225 and rng(i) <= 0.25 and ((M2[i] and c < M2[i]) or (M1[i] and H[i] < M1[i])):
            add(i, 'S10', f'나쁜 이탈 {ch*100:.2f}%')
        # ---- S11 · B9 하방 반전
        if i >= 65 and H[i] >= max(H[i - 65:i]) and c < pc and rng(i) <= 0.25 and (H[i] - L[i]) / L[i] >= 0.0175:
            add(i, 'S11', '하방 반전일'); s11.append(i)
        for j in s11[-2:]:
            if 0 < i - j <= 2 and c > H[j] and not any(x[1] == 'B9' and x[0] > D[j] for x in out[-6:]):
                add(i, 'B9', '하방 반전일 고가 탈환')
        # ---- 베이스 (B8 · S12 · S14): 35일 이상 이전 고점 아래에서 8% 이상 눌린 뒤
        if i >= 60:
            w = range(i - 60, i)
            hi_j = max(w, key=lambda j: C[j])
            if base is None or base['piv_i'] != hi_j:
                lo = min(L[hi_j:i]) if hi_j < i else L[i]
                if i - hi_j >= 25 and lo <= C[hi_j] * 0.92:
                    base = {'piv_i': hi_j, 'piv': H[hi_j], 'low': lo, 'done': False}
            if base and not base['done'] and H[i] > base['piv']:
                add(i, 'B8', '베이스 피벗 돌파'); base['done'] = True; b8_piv = base['piv']; b8_day = i; last_base_low = base['low']
        if b8_piv and i > b8_day and c < b8_piv * 0.999 and i - b8_day <= 30:
            add(i, 'S14', '베이스 돌파 실패'); b8_piv = None
        if last_base_low and c < last_base_low:
            add(i, 'S12', '베이스 저점 이탈'); last_base_low = None
    out.sort(key=lambda x: x[0])
    return out


if __name__ == '__main__':
    d = json.load(open(sys.argv[1]))['data']
    for k in ['IXIC', 'KS11']:
        R = [r for r in d[k] if r[0] >= '1999-06-01']
        s = signals(R, kr=(k == 'KS11'))
        from collections import Counter
        print(k, len(s), Counter(x[1] for x in s))
