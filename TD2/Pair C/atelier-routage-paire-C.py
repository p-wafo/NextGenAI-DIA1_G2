#!/usr/bin/env python3
"""TD 2, Pair C: routing rule adapted from atelier-routage.py.

Synthetic simulation, no API call, no key.

Resources are the five models of the DIA1-G2 TD 1 batch. A resource is
eligible for a question family only if its last attempt was correct on every
cell of that family in TD 1 (TD1/results/pivot-view.md).

Cash is a fictional cost per request, computed from the documented paid list
price (TD1/results/five-model-summary-en.csv) with a fixed token envelope.
Quota availability is supplied by the scenario, not measured from a provider.
"""
import argparse(base) tsapx@tsapx-pc:~$ sudo apt update && sudo apt install --only-upgrade -y code
[sudo] Mot de passe de tsapx : 
Atteint :1 http://fr.archive.ubuntu.com/ubuntu noble InRelease                          
Réception de :2 http://fr.archive.ubuntu.com/ubuntu noble-updates InRelease [126 kB]    
Atteint :3 https://dl.winehq.org/wine-builds/ubuntu noble InRelease                     
Ign :4 https://downloads.claude.ai/claude-desktop/apt/stable stable InRelease           
Réception de :5 https://downloads.claude.ai/claude-desktop/apt/stable stable Release [2 124 B]
Réception de :6 http://fr.archive.ubuntu.com/ubuntu noble-security InRelease [126 kB]   
Atteint :7 https://downloads.k8slens.dev/apt/debian stable InRelease                    
Réception de :8 https://dl.google.com/linux/chrome-stable/deb stable InRelease [2 548 B]
Réception de :9 https://packages.microsoft.com/repos/edge-stable stable InRelease [3 590 B]
Atteint :10 https://ppa.launchpadcontent.net/ansible/ansible/ubuntu noble InRelease     
Réception de :11 https://downloads.claude.ai/claude-desktop/apt/stable stable Release.gpg [833 B]
Atteint :12 https://ppa.launchpadcontent.net/solaar-unifying/ppa/ubuntu noble InRelease 
Réception de :13 https://packages.microsoft.com/repos/code stable InRelease [3 590 B]   
Réception de :14 https://packages.microsoft.com/repos/edge-stable stable/main amd64 Packages [67,5 kB]
Réception de :15 https://dl.google.com/linux/chrome-stable/deb stable/main amd64 Packages [1 403 B]
Réception de :16 http://fr.archive.ubuntu.com/ubuntu noble-backports InRelease [126 kB] 
Réception de :17 https://downloads.claude.ai/claude-desktop/apt/stable stable/main amd64 Packages [9 565 B]
Réception de :18 https://packages.microsoft.com/repos/code stable/main amd64 Packages [31,7 kB]
Réception de :19 http://fr.archive.ubuntu.com/ubuntu noble-updates/main amd64 Packages [1 549 kB]
Réception de :20 http://fr.archive.ubuntu.com/ubuntu noble-updates/main i386 Packages [598 kB]
Réception de :21 http://fr.archive.ubuntu.com/ubuntu noble-updates/main Translation-en [329 kB]
Réception de :22 http://fr.archive.ubuntu.com/ubuntu noble-updates/main amd64 Components [189 kB]
Réception de :23 http://fr.archive.ubuntu.com/ubuntu noble-updates/main Icons (48x48) [39,5 kB]
Réception de :24 http://fr.archive.ubuntu.com/ubuntu noble-updates/main Icons (64x64) [55,7 kB]
Réception de :25 http://fr.archive.ubuntu.com/ubuntu noble-updates/universe amd64 Packages [1 757 kB]
Réception de :26 http://fr.archive.ubuntu.com/ubuntu noble-updates/universe i386 Packages [1 172 kB]
Ign :26 http://fr.archive.ubuntu.com/ubuntu noble-updates/universe i386 Packages        
Réception de :27 http://fr.archive.ubuntu.com/ubuntu noble-updates/universe Translation-en [363 kB]
Réception de :28 http://fr.archive.ubuntu.com/ubuntu noble-updates/universe amd64 Components [388 kB]
Réception de :29 http://fr.archive.ubuntu.com/ubuntu noble-updates/multiverse amd64 Components [940 B]
Réception de :30 http://fr.archive.ubuntu.com/ubuntu noble-security/main i386 Packages [424 kB]
Réception de :31 http://fr.archive.ubuntu.com/ubuntu noble-security/main amd64 Packages [1 310 kB]
Réception de :32 http://fr.archive.ubuntu.com/ubuntu noble-security/main Translation-en [259 kB]
Réception de :33 http://fr.archive.ubuntu.com/ubuntu noble-security/main amd64 Components [55,0 kB]
Réception de :34 http://fr.archive.ubuntu.com/ubuntu noble-security/main Icons (48x48) [21,4 kB]
Réception de :35 http://fr.archive.ubuntu.com/ubuntu noble-security/main Icons (64x64) [29,7 kB]
Réception de :36 http://fr.archive.ubuntu.com/ubuntu noble-security/universe amd64 Packages [1 289 kB]
Réception de :37 http://fr.archive.ubuntu.com/ubuntu noble-security/universe i386 Packages [865 kB]
Réception de :38 http://fr.archive.ubuntu.com/ubuntu noble-security/universe Translation-en [273 kB]
Réception de :39 http://fr.archive.ubuntu.com/ubuntu noble-security/universe amd64 Components [76,8 kB]
Réception de :40 http://fr.archive.ubuntu.com/ubuntu noble-backports/main amd64 Components [5 780 B]
Réception de :41 http://fr.archive.ubuntu.com/ubuntu noble-backports/universe amd64 Components [12,6 kB]
Réception de :26 http://fr.archive.ubuntu.com/ubuntu noble-updates/universe i386 Packages [1 172 kB]
11,5 Mo réceptionnés en 16s (708 ko/s)                                                  
Lecture des listes de paquets... Fait
Construction de l'arbre des dépendances... Fait
Lecture des informations d'état... Fait      
49 paquets peuvent être mis à jour. Exécutez « apt list --upgradable » pour les voir.
Lecture des listes de paquets... Fait
Construction de l'arbre des dépendances... Fait
Lecture des informations d'état... Fait      
Les paquets suivants seront mis à jour :
  code
1 mis à jour, 0 nouvellement installés, 0 à enlever et 48 non mis à jour.
Il est nécessaire de prendre 262 Mo dans les archives.
Après cette opération, 112 Mo d'espace disque seront libérés.
Réception de :1 https://packages.microsoft.com/repos/code stable/main amd64 code amd64 1.150.0-1796795979 [262 MB]
262 Mo réceptionnés en 2min 33s (1 715 ko/s)                                            
Préconfiguration des paquets...
(Lecture de la base de données... 336180 fichiers et répertoires déjà installés.)
Préparation du dépaquetage de .../code_1.150.0-1796795979_amd64.deb ...
Dépaquetage de code (1.150.0-1796795979) sur (1.149.0-1796167719) ...
Paramétrage de code (1.150.0-1796795979) ...
Traitement des actions différées (« triggers ») pour gnome-menus (3.36.0-1.1ubuntu3) ...
Traitement des actions différées (« triggers ») pour shared-mime-info (2.4-4) ...
Traitement des actions différées (« triggers ») pour mailcap (3.70+nmu1ubuntu1.24.04.1) .
..
Traitement des actions différées (« triggers ») pour desktop-file-utils (0.27-2build1) ..
.
(base) tsapx@tsapx-pc:~$ code --version
1.150.0
c1c08d4bc39acf595a956a93846b9cd257d466af
x64
(base) tsapx@tsapx-pc:~$ 

import json

# Fixed token envelope per request (order of magnitude, assumption to check
# against the token columns of TD1/traces/traces-td1.csv).
ENVELOPE_IN = 2000
ENVELOPE_OUT = 300

FAMILIES = {
    "F1": "period (C01, C04, C05, C06, C07, C20)",
    "F2": "completed age at a date (C02, C08, C09, C11)",
    "F2b": "age at the order (C10)",
    "F3": "product list (C03, C12, C13, C14)",
    "COMB": "combinations (C15 to C19)",
}


def cash(price_in, price_out):
    """Fictional USD excluding tax for one request with the fixed envelope."""
    return round(ENVELOPE_IN * price_in / 1e6 + ENVELOPE_OUT * price_out / 1e6, 6)


# Families where the model was 100 % correct in TD 1, with the observed ratio.
COHERE = {"F1": "6/6", "F3": "4/4"}
DOTS = {"F1": "6/6", "F3": "4/4"}
OSS_20B = {"F1": "6/6", "F2b": "1/1", "F3": "4/4", "COMB": "5/5"}   # F2 3/4, C02 wrong
OSS_120B = {"F1": "6/6", "F2": "4/4", "F2b": "1/1", "F3": "4/4", "COMB": "5/5"}
QWEN = {"F2": "4/4", "F2b": "1/1", "F3": "4/4"}                     # F1 5/6 (C20 NE), COMB 0/5

RESOURCES = [
    # Free routes used in TD 1 (cash 0). list_price breaks ties between free routes.
    {"id": "cohere-north-mini-code-free", "provider": "openrouter", "access": "free",
     "families": COHERE, "list_price": 0.0, "available": True,
     "cash": 0.0, "allocation": 0.0, "reset_minutes": None},
    {"id": "dots-3-note-preview-free", "provider": "openrouter", "access": "free",
     "families": DOTS, "list_price": 0.0, "available": True,
     "cash": 0.0, "allocation": 0.0, "reset_minutes": None},
    {"id": "gpt-oss-20b-groq-free", "provider": "groq", "access": "free",
     "families": OSS_20B, "list_price": 0.075, "available": True,
     "cash": 0.0, "allocation": 0.0, "reset_minutes": None},
    {"id": "gpt-oss-120b-groq-free", "provider": "groq", "access": "free",
     "families": OSS_120B, "list_price": 0.15, "available": True,
     "cash": 0.0, "allocation": 0.0, "reset_minutes": None},
    {"id": "qwen3.8-27b-groq-free", "provider": "groq", "access": "free",
     "families": QWEN, "list_price": 0.80, "available": True,
     "cash": 0.0, "allocation": 0.0, "reset_minutes": None},
    # Paid routes of the same models (Groq Developer). Cohere and Dots: no paid route (N/A).
    {"id": "gpt-oss-20b-groq-paid", "provider": "groq", "access": "tokens",
     "families": OSS_20B, "list_price": 0.075, "available": True,
     "cash": cash(0.075, 0.30), "allocation": cash(0.075, 0.30), "reset_minutes": None},
    {"id": "gpt-oss-120b-groq-paid", "provider": "groq", "access": "tokens",
     "families": OSS_120B, "list_price": 0.15, "available": True,
     "cash": cash(0.15, 0.60), "allocation": cash(0.15, 0.60), "reset_minutes": None},
    {"id": "qwen3.8-27b-groq-paid", "provider": "groq", "access": "tokens",
     "families": QWEN, "list_price": 0.80, "available": True,
     "cash": cash(0.80, 4.00), "allocation": cash(0.80, 4.00), "reset_minutes": None},
]

CHECKS = {
    "internal": "none (first model 100 % correct on the family in TD 1)",
    "customer": "2-of-3 quorum among models 100 % correct on the family",
    "payout": "reference SQL check and human review",
}


def checks_for(request):
    family, use = request["family"], request["use"]
    if family == "F2b" and use == "internal":
        return "2-of-3 quorum (F2b rests on C10 only)"
    if family == "COMB" and use == "customer":
        return "agreement of gpt-oss-20b and gpt-oss-120b plus reference SQL check"
    return CHECKS[use]


def evidence(resource, family):
    return f"TD 1 {family} {FAMILIES[family]}: {resource['id']} {resource['families'][family]}"


def choose(request, resources):
    """Pair C policy: cheapest eligible free route, then wait, then paid route, else abstain."""
    family = request["family"]
    eligible = [r for r in resources if family in r["families"]]
    checks = checks_for(request) if family in FAMILIES else CHECKS[request["use"]]
    included = [r for r in eligible if r["available"] and r["cash"] == 0]
    if included:
        chosen = min(included, key=lambda r: (r["list_price"], r["id"]))
        return {"action": "run", "resource": chosen["id"], "cash": 0, "checks": checks,
                "reason": "cheapest eligible free route; " + evidence(chosen, family)}
    waiting = [r for r in eligible if not r["available"] and r["cash"] == 0
               and r["reset_minutes"] is not None
               and 0 < r["reset_minutes"] <= request["deadline_minutes"]]
    if waiting and request["can_wait"]:
        chosen = min(waiting, key=lambda r: (r["reset_minutes"], r["list_price"], r["id"]))
        return {"action": "defer", "resource": chosen["id"], "cash": 0, "checks": checks,
                "reason": "free route exhausted, recheck availability at wake-up; "
                          + evidence(chosen, family),
                "wake_in_minutes": chosen["reset_minutes"]}
    paid = [r for r in eligible if r["available"] and r["cash"] <= request["budget"]]
    if paid:
        chosen = min(paid, key=lambda r: (r["cash"], r["id"]))
        return {"action": "run", "resource": chosen["id"], "cash": chosen["cash"], "checks": checks,
                "reason": "paid route of a model correct on the family, within budget; "
                          + evidence(chosen, family)}
    reason = ("no model 100 % correct on this family in TD 1" if not eligible
              else "no eligible resource within deadline and budget")
    return {"action": "abstain", "resource": None, "cash": 0, "checks": checks, "reason": reason}


def scenarios():
    base = {"family": "F1", "use": "internal", "can_wait": True,
            "deadline_minutes": 120, "budget": 0.30}
    # Groq Free routes rate-limited (HTTP 429 seen in TD 1), fictional refill in 60 minutes.
    exhausted = [dict(r, available=False, reset_minutes=60)
                 if r["provider"] == "groq" and r["access"] == "free" else dict(r)
                 for r in RESOURCES]
    return [
        ("simple", base, RESOURCES),
        ("complex", {**base, "family": "COMB"}, RESOURCES),
        ("deferrable", {**base, "family": "COMB"}, exhausted),
        ("urgent", {**base, "family": "COMB", "can_wait": False, "deadline_minutes": 5}, exhausted),
        ("budget exhausted", {**base, "family": "COMB", "can_wait": False, "budget": 0}, exhausted),
        ("high impact", {**base, "family": "F2", "use": "payout"}, RESOURCES),
        ("unknown capability", {**base, "family": "F4"}, RESOURCES),
    ]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--scenario", help="show only the named scenario")
    args = parser.parse_args()
    found = False
    for name, request, resources in scenarios():
        if args.scenario and name != args.scenario:
            continue
        found = True
        print(json.dumps({"scenario": name, "nature": "simulation", "request": request,
                          "result": choose(request, resources)}))
    if not found:
        parser.error("unknown scenario")


if __name__ == "__main__":
    main()
