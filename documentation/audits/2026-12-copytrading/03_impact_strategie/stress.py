"""Chocs instantanés sur la composition d'aujourd'hui (EUR). Monde en EUR ; le dollar +X % face à l'euro ;
copies : β × monde + choc spécifique (0 ou −10 %, ex. secteur défense/Chine qui décroche)."""
FX = 1.07998
C = 5884.80 / FX; VW = 3033.85 / FX; U = 1086.42 / FX; E = 1360.0; T = C + VW + U + E
opts = {"A1 (1 360 € VWCE)": dict(c=C, v=VW + E, u=U, x=0),
        "A2 (1 360 € XEON)": dict(c=C, v=VW, u=U, x=E),
        "B 80/20 total": dict(c=0, v=0.8 * T, u=U, x=0.2 * T - U),
        "C1 1 copie 15 %": dict(c=1695.72 / FX, v=0.8 * T - 1695.72 / FX, u=U, x=0.2 * T - U)}
print("choc monde EUR | $ vs € | spécifique copies | " + " | ".join(opts))
for w, usd in ((-0.20, 0.05), (-0.35, 0.10), (-0.50, 0.10)):
    for spec in (0.0, -0.10):
        res = []
        for k, o in opts.items():
            loss = o["c"] * (1.10 * w + spec) + o["v"] * w + o["u"] * usd
            res.append(f"{100*loss/T:+.1f} % ({loss:+.0f} €)")
        print(f"{100*w:+.0f} % | +{100*usd:.0f} % | {100*spec:+.0f} % | " + " | ".join(res))
