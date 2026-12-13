/* Project plan and progress. Edit this file to update the site.
   status: "done" | "doing" | "todo"
   owner:  one of the team ids below, or null when not assigned yet. */
window.PROJECT = {
  updated: "2026-12-13",

  team: [
    { id: "arsen", name: "Արսեն Մոմջյան" },
    { id: "garegin", name: "Գարեգին Պապյան" },
    { id: "karen", name: "Կարեն Մարգարյան" }
  ],

  /* Dates are announced in class. Fill them in when known (YYYY-MM-DD). */
  milestones: [
    { title: "Թեմայի ընտրություն", date: null, done: true },
    { title: "Առաջարկ դասախոսին", date: null, done: true },
    { title: "Սևագիր", date: null, done: false },
    { title: "Վերջնական հոդված", date: null, done: false },
    { title: "Ներկայացում (15 + 5 րոպե)", date: null, done: false }
  ],

  phases: [
    {
      title: "Պլան և գրականություն",
      text: "Կարդացինք հիմնական հոդվածները, ստուգեցինք 40 աղբյուր և որոշեցինք, թե ինչ ենք ապացուցում, ինչ ենք միայն ձևակերպում։",
      tasks: [
        { t: "Թեմայի բաժանում 3 հարցի", owner: null, status: "done" },
        { t: "Աշխատանքային կայք, հոդվածի և սլայդների ձևանմուշ", owner: "garegin", status: "done" },
        { t: "Dempster–Laird–Rubin (1977), Wu (1983), Boyles (1983)", owner: "garegin", status: "done" },
        { t: "White (1982), սխալ մոդելներ", owner: "garegin", status: "done" },
        { t: "Jin et al. (2016), Dwivedi et al. (2020), Chen (1995) և դրա ուղղումը", owner: "garegin", status: "done" },
        { t: "Պիրսոնի (1894) պատմությունն և տվյալները", owner: "garegin", status: "done" },
        { t: "Գրականության ցանկ. 40 աղբյուր, հատորներն ու DOI-ները ստուգված", owner: "garegin", status: "done" },
        { t: "Որոշում. ինչ ենք ապացուցում, ինչ ենք միայն ձևակերպում", owner: "garegin", status: "done" },
        { t: "Պլանը համեմատել թեմայի պահանջների հետ", owner: "garegin", status: "done" }
      ]
    },
    {
      title: "Տեսություն",
      text: "Հոդվածի 2–6 բաժինները. մոդելը, EM-ի աճը, զուգամիտությունը, ճշգրտությունը, սխալ մոդելը։",
      tasks: [
        { t: "Մոդել և EM-ի բանաձևերի դուրսբերում", owner: null, status: "doing" },
        { t: "Ապացույց. ճշմարտանմանությունը չի նվազում", owner: null, status: "doing" },
        { t: "M-քայլի դուրսբերում (հավելված)", owner: null, status: "todo" },
        { t: "Wu-ի թեորեմ, ստացիոնար կետեր, անշարժ կետի օրինակ", owner: null, status: "todo" },
        { t: "Զուգամիտության արագություն և բացակայող ինֆորմացիա", owner: null, status: "done" },
        { t: "Ցենզուրացված տվյալներ. արագությունը (n − r)/n է", owner: null, status: "done" },
        { t: "Արագացում. Aitken, SQUAREM", owner: null, status: "todo" },
        { t: "Նույնականացելիություն, անսահմանափակ ճշմարտանմանություն", owner: null, status: "done" },
        { t: "Ասիմպտոտիկ ճշգրտություն, ստանդարտ սխալներ (Louis, SEM), սկզբնակետ", owner: null, status: "done" },
        { t: "Սխալ մոդել. KL պրոյեկցիա, սենդվիչ դիսպերսիա", owner: null, status: "todo" },
        { t: "Ավելորդ բաղադրիչ. θ ← θ − θ³ և n^(−1/4)", owner: null, status: "todo" },
        { t: "Բաղադրիչների քանակ. BIC, ICL, LRT-ի խնդիրը", owner: null, status: "todo" }
      ]
    },
    {
      title: "Սիմուլյացիաներ",
      text: "EM-ը զրոյից, հետո յոթ փորձ, որոնցում իրական պատասխանը հայտնի է։",
      tasks: [
        { t: "EM-ը զրոյից (Python, NumPy)", owner: null, status: "doing" },
        { t: "Համեմատություն mclust-ի և mixtools-ի հետ (R)", owner: null, status: "todo" },
        { t: "Փորձ 1. բաժանվածություն, արագություն, SQUAREM", owner: null, status: "todo" },
        { t: "Փորձ 2. սկզբնակետ, լոկալ մաքսիմումներ, պիտակներ", owner: null, status: "todo" },
        { t: "Փորձ 3. σ → 0 փլուզում", owner: null, status: "todo" },
        { t: "Փորձ 4. ավելորդ բաղադրիչ", owner: null, status: "todo" },
        { t: "Փորձ 5. սխալ մոդել", owner: null, status: "todo" },
        { t: "Փորձ 6. վստահության միջակայքերի ծածկույթ", owner: null, status: "todo" },
        { t: "Փորձ 7. ցենզուրացված տվյալներ", owner: null, status: "todo" }
      ]
    },
    {
      title: "Իրական տվյալներ",
      text: "Հինգ օրինակ, որոնցից յուրաքանչյուրը ցույց է տալիս մեկ երևույթ։",
      tasks: [
        { t: "Պիրսոնի խեցգետինները. EM, մոմենտներ, մեկ թեք բաշխում", owner: null, status: "doing" },
        { t: "Մարդկանց հասակ (NHANES). խառնուրդ առանց երկու գագաթի", owner: null, status: "todo" },
        { t: "Old Faithful գեյզեր", owner: null, status: "todo" },
        { t: "Գալակտիկաների արագություններ. քանի՞ բաղադրիչ", owner: null, status: "todo" },
        { t: "Պինգվիններ. մոդելային կլաստերավորում", owner: null, status: "todo" }
      ]
    },
    {
      title: "Հոդված և ներկայացում",
      text: "Գրում ենք, խմբագրում ենք իրար բաժինները, փորձում ենք ներկայացումը։",
      tasks: [
        { t: "Հոդվածի սևագիր", owner: null, status: "todo" },
        { t: "Սլայդներ", owner: null, status: "todo" },
        { t: "Փորձնական ներկայացում, ժամաչափով", owner: null, status: "todo" },
        { t: "Հնարավոր հարցերի ցուցակ և պատասխաններ", owner: null, status: "todo" }
      ]
    }
  ],

  /* What the paper and the slides contain right now. */
  paper: [
    { title: "Ներածություն", status: "doing" },
    { title: "Գաուսյան խառնուրդներ և EM ալգորիթմ", status: "doing" },
    { title: "Ինչո՞ւ է EM-ն աշխատում", status: "doing" },
    { title: "Զուգամիտության արագություն", status: "doing" },
    { title: "Ճշգրտություն և նույնականացելիություն", status: "doing" },
    { title: "Սխալ մոդել", status: "todo" },
    { title: "Սիմուլյացիոն ուսումնասիրություն", status: "todo" },
    { title: "Իրական տվյալներ", status: "todo" },
    { title: "Քննարկում", status: "todo" }
  ],
  slides: [
    { title: "Վերնագիր և հարց", status: "doing" },
    { title: "Ի՞նչ է խառնուրդը", status: "doing" },
    { title: "EM-ն երկու քայլով", status: "doing" },
    { title: "Կենդանի ցուցադրություն", status: "done" },
    { title: "Արդյունքներ", status: "todo" },
    { title: "Եզրակացություն", status: "todo" }
  ]
};
