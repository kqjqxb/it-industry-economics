"""Джерела, знайдені за пошуковими рядками, і результат їх відбору.

Кожне унікальне джерело: (назва, адреса, рядок пошуку, тип, рішення, причина, релевантність).
Тип: P – первинне дослідження або первинні дані, S – вторинний матеріал (новина, передрук).
Рішення: I – включено, E – виключено. Дублікати (та сама сторінка з іншими параметрами
посилання) у перелік не входять, їх кількість задано окремо.
"""

QUERIES = {
    "Q1": 'зарплати розробників ("DOU" OR "опитування") AND ("медіана" OR "динаміка") AND 2015..2026',
    "Q2": '("software developer" OR "software engineer") AND ("salary survey" OR "median salary") '
          'AND ("trend" OR "2020..2025")',
    "Q3": '("IT Ukraine" OR "IT Research Ukraine") AND ("зарплати" OR "кількість спеціалістів")',
    "Q4": '("Djinni" OR "DOU") AND ("зарплати" OR "вакансії") AND ("розробники") AND 2026',
    "D": "прямий пошук первинних даних і офіційної статистики",
}
# Кількість посилань у видачі за кожним рядком (разом з дублікатами).
HITS = {"Q1": 16, "Q2": 19, "Q3": 9, "Q4": 14, "D": 4}

ACCESSED = "02.12.2026"
SOURCES = [
    # ---- включені первинні джерела
    ("Зарплатні опитування DOU.ua 2015–2026, сирі анкети (CSV)",
     "https://github.com/devua/csv/tree/master/salaries", "D", "P", "I",
     "первинні дані 22 хвиль опитування, повна динаміка за 11 років", "висока"),
    ("Зарплати українських розробників — літо 2026",
     "https://dou.ua/lenta/articles/salary-report-devs-summer-2026/", "Q4", "P", "I",
     "офіційні медіани червня 2026 р. для перевірки власного розрахунку", "висока"),
    ("BLS OEWS: Software Developers (15-1132, 15-1252), May 2016–2023",
     "https://www.bls.gov/oes/2023/may/oes151252.htm", "D", "P", "I",
     "офіційна статистика зарплат розробників у США", "висока"),
    ("BLS Occupational Outlook Handbook: Software Developers",
     "https://www.bls.gov/ooh/computer-and-information-technology/software-developers.htm", "D", "P", "I",
     "медіанна зарплата в США за травень 2025 р.", "висока"),
    ("BLS Consumer Price Index CPI-U (серія CUUR0000SA0)",
     "https://data.bls.gov/timeseries/CUUR0000SA0", "D", "P", "I",
     "дефлятор для переведення доларових зарплат у реальні", "висока"),
    ("QA почали заробляти більше. Зарплати тестувальників — літо 2025",
     "https://dou.ua/lenta/articles/salary-report-qa-summer-2025/", "Q1", "P", "I",
     "динаміка суміжної спеціалізації (QA) за 2011–2025 рр.", "середня"),
    ("Портрет айтівця 2024. Як змінилося українське IT за 10 років",
     "https://dou.ua/lenta/articles/portrait-2024/", "Q3", "P", "I",
     "структура ринку праці: частка початківців, гіг-контракти", "середня"),
    ("IT Research Ukraine 2025",
     "https://happymonday.ua/it-research-ukraine-2025", "Q3", "P", "I",
     "кількість ІТ-фахівців в Україні та за кордоном", "середня"),
    ("Stack Overflow Developer Survey 2025: Work",
     "https://survey.stackoverflow.co/2025/work", "Q2", "P", "I",
     "світові медіани за ролями і країнами, зміна за рік", "середня"),
    # ---- первинні, але виключені
    ("Stack Overflow Developer Survey 2024: Work", "https://survey.stackoverflow.co/2024/work",
     "Q2", "P", "E", "дублює 2025 р. без нових для теми показників", "низька"),
    ("Stack Overflow Developer Survey 2021", "https://survey.stackoverflow.co/2021", "Q2", "P", "E",
     "лише медіани за мовами без розбивки за країнами", "низька"),
    ("Stack Overflow Developer Survey 2020", "https://survey.stackoverflow.co/2020", "Q2", "P", "E",
     "лише медіани за мовами без розбивки за країнами", "низька"),
    ("Зарплати фахівців з Design, HR, Marketing та інших — літо 2025",
     "https://dou.ua/lenta/articles/salary-report-non-tech-summer-2025/", "Q1", "P", "E",
     "нетехнічні спеціальності поза аспектом", "низька"),
    ("Зарплати менеджерів в IT, літо 2025", "https://dou.ua/lenta/articles/salary-report-managers-summer-2025/",
     "Q3", "P", "E", "менеджерські посади поза аспектом", "низька"),
    ("Зарплати українських тестувальників, зима 2026", "https://dou.ua/goto/qTYk", "Q4", "P", "E",
     "дублює дані про QA з літа 2025 р.", "низька"),
    ("Чи справді айтівці йдуть на менші зарплати, змінюючи роботу",
     "https://dou.ua/lenta/news/salary-at-new-job/", "Q1", "P", "E",
     "вузьке питання зміни роботи, не динаміка рівня зарплат", "низька"),
    ("Statista: Worldwide developer survey average salaries",
     "https://www.statista.com/statistics/793602/worldwide-developer-survey-average-salaries", "Q2", "P", "E",
     "платний доступ, методологія не розкрита", "—"),
    ("OECD.AI: Stack Overflow survey data", "https://oecd.ai/en/stackoverflow-survey-data", "Q2", "P", "E",
     "переупакування даних Stack Overflow", "низька"),
    # ---- вторинні матеріали (новини, передруки, блоги) – виключено
    *[(title, url, q, "S", "E", "вторинний матеріал: переказ первинного звіту", "—") for title, url, q in [
        ("Скільки заробляють українські розробники", "https://news.finance.ua/ua/skil-ky-zaroblyayut-ukrains-ki-rozrobnyky-1768399697", "Q1"),
        ("Зарплати розробників застигли, але на Python почали заробляти більше", "https://mezha.ua/news/zarplati-ukrajinskih-rozrobnikiv-zastigli-ale-na-python-pochali-zaroblyati-bilshe-doslidzhennya-dou-313190/", "Q1"),
        ("Медіанна зарплата розробників втрималась на $3450", "https://dev.ua/news/medianna-zarplata-rozrobnykiv-v-ukraini-vtrymalas-na-3450-ale-dzhuny-i-seniory-prosily-doslidzhennia-dou-1768210252", "Q1"),
        ("Зарплата розробників за пів року знизилась на 6%", "https://dev.ua/news/zarplata-rozrobnykiv-za-piv-roku-znyzylas-na-6-1736760181", "Q1"),
        ("Ukrainian developers salary winter 2026", "https://mezha.ua/news/ukrainian-developers-salary-winter-2026-307670/", "Q1"),
        ("Зарплати в українському IT у 2025: тенденції", "https://24tv.ua/business/zarplati-ukrayinskomu-it-2025-tendentsiyi-insayti_n2864840", "Q1"),
        ("Зарплати в IT помірно зросли", "https://24tv.ua/business/zarplati-it-zrosli-de-nayvishhi-zarplati-hto-mozhe-zaroblyati_n3105283", "Q1"),
        ("Медіана зарплат IT-розробників зросла до $3450", "https://forbes.ua/news/mediana-zarplat-it-rozrobnikiv-zrosla-do-3450-khto-z-ukrainskikh-aytivtsiv-zaroblyae-naybilshe-doslidzhennya-dou-12012026-35431", "Q1"),
        ("Як змінилися зарплати українських IT-розробників за півріччя", "https://epravda.com.ua/biznes/yak-zminilisya-zarplati-ukrajinskih-it-rozrobnikiv-za-pivrichchya-doslidzhennya-823608/", "Q1"),
        ("В останні пів року зарплати падають лише у мідлів", "https://dev.ua/news/v-ostanni-pivroku-zarplaty-padaiut-lyshe-u-midliv-u-synioriv-zrostannia-pro-shcho-kazhe-zarplatne-opytuvannia-dou-1751959907", "Q1"),
        ("IT salaries: Engineering managers earn the highest salaries in Germany", "https://heise.de/-10504416", "Q2"),
        ("36kr: developer salaries", "https://eu.36kr.com/en/p/3402628843964551", "Q2"),
        ("Stack Overflow Developer Income and Opinion Analysis (студентський проєкт)", "https://pages.github.coecis.cornell.edu/info3312-sp25/proj-01-dank-extra/presentation.html", "Q2"),
        ("The 2025 Developer Survey results are here", "https://stackoverflow.blog/2025/07/29/developers-remain-willing-but-reluctant-to-use-ai-the-2025-developer-survey-results-are-here/", "Q2"),
        ("The New Stack: developer survey", "https://thenewstack.io/?p=22753118", "Q2"),
        ("Stack Overflow Developer Survey 2020: salary data", "https://www.freecodecamp.org/news/stack-overflow-developer-survey-2020-programming-language-framework-salary-data/", "Q2"),
        ("Software developer salaries are surging in the UK", "https://www.itpro.com/software/development/software-developer-salaries-are-surging-in-the-uk-as-ai-skills-gaps-drives-demand", "Q2"),
        ("Stories from our survey: salary in the time of pandemic", "https://stackoverflow.blog/salaries/", "Q2"),
        ("UK developer pay hits record levels", "https://itbrief.co.uk/story/uk-developer-pay-hits-record-levels-as-ai-skills-drive-demand", "Q2"),
        ("Developer jobs are not dead but the salary ladder is changing", "https://dev.to/jenueldev/developer-jobs-are-not-dead-but-the-salary-ladder-is-changing-2hbf", "Q2"),
        ("Мінфін: стан IT-галузі 2025", "https://minfin.com.ua/ua/2025/12/13/164186678/", "Q3"),
        ("DOU: матеріал за коротким посиланням", "https://dou.ua/goto/CCeZ", "Q3"),
        ("Скільки заробляють розробники: дані за липень", "https://news.finance.ua/ua/skil-ky-zaroblyayut-rozrobnyky-v-ukraini-dani-za-lypen", "Q4"),
        ("Як змінилися зарплати розробників з 2023 року", "https://dev.ua/news/yak-zminylysia-zarplaty-rozrobnykiv-v-ukraini-z-2023-roku-1778055922", "Q4"),
        ("Як змінилися зарплати розробників з 2023 року (інфографіка)", "https://news.finance.ua/ua/yak-zminylysya-zarplaty-rozrobnykiv-v-ukraini-z-2023-roku-infohrafika", "Q4"),
        ("Зарплати в IT 2026: Python і Data Science серед лідерів", "https://news.finance.ua/ua/zarplaty-v-it-2026-python-i-data-science-sered-lideriv", "Q4"),
        ("Топ наймів на Djinni у 2025", "https://dev.ua/news/top-naimy-na-djinni-u-2025-1767870056", "Q4"),
        ("Як змінюється зарплата розробника з досвідом: аналіз Djinni", "https://news.finance.ua/ua/yak-zminyuyet-sya-zarplata-rozrobnyka-z-dosvidom-analiz-djinni-infohrafika", "Q4"),
        ("Компанії почали наймати менш досвідчених IT-спеціалістів", "https://news.finance.ua/ua/kompanii-pochaly-naymaty-mensh-dosvidchenyh-it-specialistiv-infohrafika", "Q4"),
    ]],
]

# Бібліографічний опис включених джерел (порядок = номери посилань [n] у звіті).
CITATIONS = {
    "https://github.com/devua/csv/tree/master/salaries":
        "DOU.ua. Зарплатні опитування DOU.ua 2015–2026 рр.: сирі дані анкет. GitHub. URL: "
        "https://github.com/devua/csv/tree/master/salaries",
    "https://dou.ua/lenta/articles/salary-report-devs-summer-2026/":
        "Редакція DOU. Зарплати українських розробників — літо 2026. DOU.ua. 13.07.2026. URL: "
        "https://dou.ua/lenta/articles/salary-report-devs-summer-2026/",
    "https://www.bls.gov/oes/2023/may/oes151252.htm":
        "U.S. Bureau of Labor Statistics. Occupational Employment and Wage Statistics: 15-1252 "
        "Software Developers, May 2023 (а також випуски May 2016–2022). URL: "
        "https://www.bls.gov/oes/2023/may/oes151252.htm",
    "https://www.bls.gov/ooh/computer-and-information-technology/software-developers.htm":
        "U.S. Bureau of Labor Statistics. Occupational Outlook Handbook: Software Developers, Quality "
        "Assurance Analysts, and Testers. URL: "
        "https://www.bls.gov/ooh/computer-and-information-technology/software-developers.htm",
    "https://data.bls.gov/timeseries/CUUR0000SA0":
        "U.S. Bureau of Labor Statistics. Consumer Price Index for All Urban Consumers (CPI-U), "
        "series CUUR0000SA0. URL: https://data.bls.gov/timeseries/CUUR0000SA0",
    "https://dou.ua/lenta/articles/salary-report-qa-summer-2025/":
        "Редакція DOU. QA почали заробляти більше. Зарплати тестувальників — літо 2025. DOU.ua. "
        "URL: https://dou.ua/lenta/articles/salary-report-qa-summer-2025/",
    "https://dou.ua/lenta/articles/portrait-2024/":
        "Редакція DOU. Портрет айтівця 2024. Як змінилося українське IT за 10 років. DOU.ua. URL: "
        "https://dou.ua/lenta/articles/portrait-2024/",
    "https://happymonday.ua/it-research-ukraine-2025":
        "IT Research Ukraine 2025: дослідження ІТ-індустрії України. HappyMonday. URL: "
        "https://happymonday.ua/it-research-ukraine-2025",
    "https://survey.stackoverflow.co/2025/work":
        "Stack Overflow. 2025 Developer Survey: Work. URL: https://survey.stackoverflow.co/2025/work",
}
