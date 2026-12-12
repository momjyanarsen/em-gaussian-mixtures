# Ե՞րբ է EM ալգորիթմը աշխատում

**Զուգամիտություն, ճշգրտություն և մոդելի սխալ ընտրություն Գաուսյան խառնուրդներում**

*When Does the EM Algorithm Work? Convergence, Accuracy and Model Misspecification in Gaussian Mixtures*

Կիրառական վիճակագրության պրոյեկտ, ASDS, ԵՊՀ, 2026 աշուն։
Թիմ՝ Արսեն Մոմջյան, Գարեգին Պապյան, Կարեն Մարգարյան։ Դասախոս՝ Միքայել Պողոսյան։

## Ինչ կա այստեղ

| Թղթապանակ | Բովանդակություն |
|---|---|
| `index.html` | Աշխատանքային կայք՝ ներդիրներով. Ակնարկ (կենդանի EM ցուցադրություն), Պլան, Առաջընթաց, Հոդված, Ներկայացում։ Ներդիրը բացվում է հասցեով, օր.՝ `index.html#plan` |
| `assets/progress.js` | Պլանը և առաջադրանքների կարգավիճակը. **փոխեք այստեղ**, և կայքը կթարմանա |
| `assets/` | Ոճեր, տառատեսակներ, EM-ի JavaScript իրականացումը (`em-core.js`, `em-demo.js`) |
| `paper/index.html` | Հոդվածը (HTML, A4 էջեր) |
| `paper/paper.pdf` | Հոդվածի PDF-ը |
| `paper/figures/` | Նկարներ, որոնք ստեղծում են `code/fig_*.py` սկրիպտները |
| `slides/index.html` | Ներկայացումը (16:9, ← → ստեղներ, F՝ ամբողջ էկրան) |
| `slides/slides.pdf` | Սլայդների PDF-ը |
| `code/em_gmm.py` | EM-ը զրոյից (NumPy), d-չափանի, լրիվ կովարիացիայով |
| `data/` | Իրական տվյալներ (դեռ դատարկ) |
| `tools/build-pdf.sh` | PDF-ների կառուցում Chrome-ով |

## Ինչպես աշխատել

```bash
# 1. Կայքը տեղում դիտելու համար (Chrome-ը file:// էջերում տառատեսակներ չի բեռնում)
python3 -m http.server 8000      # հետո բացել http://localhost:8000

# 2. Կոդը և նկարները
pip install -r code/requirements.txt
cd code
python3 em_gmm.py                # ինքնաստուգում. վերականգնում է հայտնի խառնուրդը
python3 fig_bimodality.py        # Նկար 1
python3 fig_em_iterations.py     # Նկար 2

# 3. PDF-ները (հոդված և սլայդներ)
tools/build-pdf.sh
```

## Կանոններ

- Հոդվածում դեռ չգրված մասերը `<aside class="todo">` բլոկներն են։ Ստուգման կարիք ունեցող պնդումները նշված են `class="check"`-ով (կարմիր գծիկավոր ընդգծում)։
- Յուրաքանչյուր նկար ունի իր սկրիպտը `code/`-ում և ֆիքսված seed։ Նկարը ձեռքով չենք փոխում, միայն սկրիպտով։
- Գույները բոլոր տեղերում նույնն են (`assets/tokens.css`, `code/style.py`). լազուր՝ առաջին բաղադրիչ, մորեգույն՝ երկրորդ, մուգ՝ խառնուրդ։
- Աշխատանքից հետո թարմացրեք `assets/progress.js`-ը։

## Լիցենզիաներ

Noto Serif Armenian և Noto Sans Armenian տառատեսակները՝ SIL Open Font License 1.1։ KaTeX-ը բեռնվում է jsDelivr-ից (MIT)։
