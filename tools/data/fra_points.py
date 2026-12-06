# Hungary FRA horizontal entry/exit points (AIP Hungary ENR 4.4.1, eAIP effective 2026-06-11, AIRAC AMDT 005/2026)
# Fields: name, lat DDMMSS N, lon DDDMMSS E, role (E/X/EX), lower, upper, entering parity, exiting parity, remark
# Parity "ODD"/"EVEN"/"-" = no parity published in the AIP row. Band: 9500 FT AMSL -> upper FL of the entry/exit band.
P = [
 ("ABULI","482903","0202912","X","9500ft","FL245","-","EVEN",""),
 ("ALAMU","474413","0181948","E","9500ft","FL245","ODD","-",""),
 ("AMRAX","480529","0192158","X","9500ft","FL245","-","EVEN",""),
 ("BABIT","455554","0185544","EX","","", "EVEN","ODD","no band published in the row"),
 ("BADOR","473425","0220629","X","9500ft","FL105","-","-",""),
 ("BAREB","454446","0182448","EX","9500ft","FL205","EVEN","ODD","DEP LHBP mandatory; see AIP Croatia"),
 ("BALAP","480405","0191500","E","9500ft","FL245","ODD","-",""),
 ("BUDOP","464115","0212948","EX","9500ft","FL105","-","-",""),
 ("DEGET","462937","0211602","E","9500ft","FL175","EVEN","-",""),
 ("DEMOP","481029","0200325","EX","9500ft","FL245","EVEN","ODD",""),
 ("DIMLO","464101","0162522","EX","9500ft","FL125","ODD","EVEN","DEP LOWW mandatory; (AD) LJMB see AIP Slovenia"),
 ("ERGOM","474830","0184359","E","9500ft","FL245","ODD","-",""),
 ("ETNIK","483410","0204226","EX","9500ft","FL245","-","-",""),
 ("GEMTO","480800","0223540","X","","","-","ODD","no band published in the row"),
 ("GOXGE","462216","0211149","E","9500ft","FL175","EVEN","-",""),
 ("INVED","460928","0202405","X","9500ft","FL175","-","ODD",""),
 ("IZDUW","472039","0215524","EX","9500ft","FL105","-","-",""),
 ("KARIL","474738","0222632","EX","9500ft","FL105","-","-",""),
 ("KEKED","483123","0211729","EX","9500ft","FL245","ODD","EVEN",""),
 ("KENIN","482142","0215538","EX","9500ft","FL245","ODD","EVEN",""),
 ("KEROP","461104","0194148","X","","","-","ODD","DEP LHBP mandatory (XD)"),
 ("KOPRY","461425","0165746","EX","9500ft","FL205","ODD","EVEN","(A) LHBP, (D) LDZA; see AIP Croatia"),
 ("LITKU","481350","0193555","X","9500ft","FL245","-","EVEN","SID final point LHBP (XD)"),
 ("LONLA","482024","0221911","EX","","","EVEN","ODD","no band published in the row"),
 ("MEGIK","471230","0215140","E","9500ft","FL105","-","-",""),
 ("MOPUG","460949","0204229","E","9500ft","FL175","EVEN","-",""),
 ("NARKA","471454","0215136","EX","9500ft","FL105","-","-",""),
 ("NEKIN","462426","0164212","X","9500ft","FL205","-","-","(A) LDZA; see AIP Croatia (XA)"),
 ("ODCIH","465158","0213606","EX","9500ft","FL105","-","-",""),
 ("OSDUK","454715","0180801","X","9500ft","FL205","-","ODD","DEP LHBP mandatory, (A) LDOS (XAD)"),
 ("PARAK","460950","0200539","EX","","","EVEN","ODD","ARR LHBP mandatory (EXA); no band published"),
 ("PATAK","480423","0190738","X","9500ft","FL245","-","EVEN",""),
 ("PITOK","481929","0202218","EX","9500ft","FL245","ODD","EVEN",""),
 ("SOPRO","473516","0164809","EX","","9500ft","ODD","EVEN","only BELOW 9500 FT AMSL"),
 ("TEGRI","461546","0210616","X","9500ft","FL175","-","ODD",""),
 ("TONDO","460250","0192121","E","","","EVEN","-","no band published in the row"),
 ("VAMOG","474714","0173945","EX","9500ft","FL245","ODD","EVEN",""),
 ("VEBAL","455929","0171748","EX","9500ft","FL205","ODD","EVEN","DEP LHBP mandatory (EXAD); see AIP Croatia"),
 ("WESTE","480723","0192944","EX","9500ft","FL245","-","-",""),
 ("XOMBA","474524","0180343","EX","9500ft","FL245","ODD","EVEN","ARR LZIB mandatory"),
]
# Non-FRA entry/exit points of LHNY TIZ2/RMZ2 (not FRA): ANIWE 480930N 0212630E, ONNIS 475800N 0215800E


def dms(s, deg_digits):
    d = int(s[:deg_digits]); m = int(s[deg_digits:deg_digits+2]); sec = int(s[deg_digits+2:])
    return d + m/60 + sec/3600


def points():
    out = []
    for n, la, lo, role, lo_b, up_b, pin, pout, rem in P:
        out.append(dict(name=n, lat=dms(la, 2), lon=dms(lo, 3), lat_s=la, lon_s=lo, role=role, lower=lo_b, upper=up_b,
                        par_in=pin, par_out=pout, remark=rem))
    return out

if __name__ == "__main__":
    pts = points(); print(len(pts)); print(pts[0])
