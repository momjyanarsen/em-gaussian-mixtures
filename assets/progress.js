/* Project plan and progress. Edit this file to update the site.
   status: "done" | "doing" | "todo"
   owner:  one of the team ids below, or null when not assigned yet. */
window.PROJECT = {
  updated: "2026-12-12",

  team: [
    { id: "arsen", name: "Արսեն Մոմջյան" },
    { id: "garegin", name: "Գարեգին Պապյան" },
    { id: "karen", name: "Կարեն Մարգարյան" }
  ],

  /* Dates are announced in class. Fill them in when known (YYYY-MM-DD). */
  milestones: [
    { title: "Թեմայի ընտրություն", date: null, done: true },
    { title: "Առաջարկ դասախոսին", date: null, done: false },
    { title: "Սևագիր", date: null, done: false },
    { title: "Վերջնական հոդված", date: null, done: false },
    { title: "Ներկայացում (15 + 5 րոպե)", date: null, done: false }
  ],

  phases: [
    {
      title: "Պլան և գրականություն",
      text: "Կարդում ենք հիմնական հոդվածները և որոշում, թե ինչ ենք ապացուցում, ինչ ենք միայն նշում։",
      tasks: [
        { t: "Թեմայի բաժանում 3 հարցի", owner: null, status: "done" },
        { t: "Աշխատանքային կայք, հոդվածի և սլայդների ձևանմուշ", owner: "garegin", status: "done" },
        { t: "Dempster–Laird–Rubin (1977), Wu (1983)", owner: null, status: "todo" },
        { t: "White (1982), սխալ մոդելներ", owner: null, status: "todo" },
        { t: "Jin et al. (2016), Dwivedi et al. (2020)", owner: null, status: "todo" },
        { t: "Ստուգել Պիրսոնի (1894) պատմությունը և տվյալները", owner: null, status: "todo" }
      ]
    },
    {
      title: "Տեսություն",
      text: "Հոդվածի 2–5 բաժինները. մոդելը, EM-ի աճը, զուգամիտությունը, ճշգրտությունը, սխալ մոդելը։",
      tasks: [
        { t: "Մոդել և EM-ի բանաձևերի դուրսբերում", owner: null, status: "doing" },
        { t: "Ապացույց. ճշմարտանմանությունը չի նվազում", owner: null, status: "doing" },
        { t: "Wu-ի թեորեմ, ստացիոնար կետեր, անշարժ կետի օրինակ", owner: null, status: "todo" },
        { t: "Զուգամիտության արագություն և բացակայող ինֆորմացիա", owner: null, status: "todo" },
        { t: "Նույնականացելիություն, անսահմանափակ ճշմարտանմանություն", owner: null, status: "todo" },
        { t: "Սխալ մոդել. KL պրոյեկցիա, սենդվիչ դիսպերսիա", owner: null, status: "todo" }
      ]
    },
    {
      title: "Սիմուլյացիաներ",
      text: "EM-ը զրոյից, հետո վեց փորձ, որոնցում իրական պատասխանը հայտնի է։",
      tasks: [
        { t: "EM-ը զրոյից (Python, NumPy)", owner: null, status: "doing" },
        { t: "Համեմատություն պատրաստի փաթեթի հետ", owner: null, status: "todo" },
        { t: "Փորձ 1. բաժանվածություն և արագություն", owner: null, status: "todo" },
        { t: "Փորձ 2. սկզբնարժեքավորում և լոկալ մաքսիմումներ", owner: null, status: "todo" },
        { t: "Փորձ 3. σ → 0 փլուզում", owner: null, status: "todo" },
        { t: "Փորձ 4. ավելորդ բաղադրիչ", owner: null, status: "todo" },
        { t: "Փորձ 5. սխալ մոդել", owner: null, status: "todo" },
        { t: "Փորձ 6. վստահության միջակայքերի ծածկույթ", owner: null, status: "todo" }
      ]
    },
    {
      title: "Իրական տվյալներ",
      text: "Չորս օրինակ, որոնցից յուրաքանչյուրը ցույց է տալիս մեկ երևույթ։",
      tasks: [
        { t: "Մարդկանց հասակ. խառնուրդ առանց երկու գագաթի", owner: null, status: "todo" },
        { t: "Old Faithful գեյզեր", owner: null, status: "todo" },
        { t: "Գալակտիկաների արագություններ. քանի՞ բաղադրիչ", owner: null, status: "todo" },
        { t: "Պինգվիններ. թաքցված տեսակներ", owner: null, status: "todo" }
      ]
    },
    {
      title: "Հոդված և ներկայացում",
      text: "Գրում ենք, խմբագրում իրար բաժինները, փորձում ենք ներկայացումը։",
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
    { title: "Ինչու է EM-ը աշխատում", status: "doing" },
    { title: "Զուգամիտության արագություն", status: "todo" },
    { title: "Ճշգրտություն և նույնականացելիություն", status: "todo" },
    { title: "Սխալ մոդել", status: "todo" },
    { title: "Սիմուլյացիոն ուսումնասիրություն", status: "todo" },
    { title: "Իրական տվյալներ", status: "todo" },
    { title: "Քննարկում", status: "todo" }
  ],
  slides: [
    { title: "Վերնագիր և հարց", status: "doing" },
    { title: "Ի՞նչ է խառնուրդը", status: "doing" },
    { title: "EM-ը երկու քայլով", status: "doing" },
    { title: "Կենդանի ցուցադրություն", status: "done" },
    { title: "Արդյունքներ", status: "todo" },
    { title: "Եզրակացություն", status: "todo" }
  ]
};
