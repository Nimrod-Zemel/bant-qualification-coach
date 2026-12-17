<!-- THIRD-PARTY: founder-skills (page structure, rewritten). See THIRD_PARTY_NOTICES.md. -->
<p align="center">
  <img src="assets/header.png" alt="מאמן BANT. איפה הליד עומד, לפי ראיות. סקיל למייסדים בשלב מוקדם." />
</p>

[![CI](https://github.com/Nimrod-Zemel/bant-qualification-coach/actions/workflows/ci.yml/badge.svg)](https://github.com/Nimrod-Zemel/bant-qualification-coach/actions/workflows/ci.yml)
[![License: Apache 2.0](https://img.shields.io/badge/license-Apache%202.0-blue.svg)](LICENSE)
[![Python 3.9+](https://img.shields.io/badge/python-3.9%2B-blue.svg)](https://www.python.org/downloads/)
[![Agent Skills](https://img.shields.io/badge/Agent_Skills-compatible-3FB27F.svg)](https://agentskills.io)
[![Claude Code plugin](https://img.shields.io/badge/Claude_Code-plugin-D97757?logo=claude&logoColor=fff)](https://code.claude.com/docs/en/plugins)
[![Python packages: none](https://img.shields.io/badge/python_packages-none-3FB27F.svg)](SECURITY.md)

**מאמן BANT למייסד בשלב מוקדם: ציון לכל ליד מכירה על תקציב, סמכות, צורך ולוח זמנים, מה עוד חסר, ומה השאלה הבאה שכדאי לשאול.** מאת [נמרוד זמל](https://github.com/Nimrod-Zemel), על בסיס מדריך ה-BANT של [Dan Launchpad](https://www.danlaunchpad.co.il/), התוכנית להאצת מיזמים של אוניברסיטת תל אביב.

כששואלים בינה מלאכותית אם ליד שווה משהו, היא עונה לפי מצב הרוח של ההודעה. "הייתה פגישה מעולה, הם התלהבו" חוזר כליד חם. הסקיל הזה עובד הפוך. כל שורה בציון היא ראיה: מה שהלקוח אמר, אחרי בדיקה מול התמלול כשיש כזה, או מה שהלקוח נתן. מה שאפשר לחשב מחושב בקוד, והכללים כתובים כנתונים: הרמה של כל אות, מה חסר, והשאלה הבאה. וההמלצה היא המלצה בלבד. היא מגיעה עם מה שהיא נשענת עליו, עם מה שהמנוע לא רואה, ועם שאלה חזרה אליך. המייסד מחליט.

הסקיל מכסה שלושה דברים: ראיות וציון, מה חסר והשאלה הבאה, וההמלצה עם ההחלטה שלך לצידה.

גרסה 0.1.0. המנוע נבדק בכל דחיפה לגיט. סשן מלא עם מודל עוד לפנינו: [מפת הדרכים](ROADMAP.md) אומרת מה נבנה ומה הבא בתור.

[באנגלית: README.md](README.md)

## מה יש בפנים

סקיל אחד, בפלאגין אחד. הסקיל הוא תיקייה שעובדת גם לבד.

- **מאמן BANT** ([`bant-qualification-coach`](bant-qualification-coach/skills/bant-qualification-coach)): ציון של ליד לפי ראיות, מה חסר, השאלה הבאה, והמלצה שהיא המלצה בלבד.

זה אותו BANT שנמצא ב-[BizDev CBO](https://github.com/Nimrod-Zemel/bizdev-cbo), החבילה המלאה של סקילי הפיתוח העסקי מאת אותו מחבר. אפשר לקחת את הסקיל הזה לבד, את כל ה-CBO, או את שניהם. שניהם קוראים את אותו `venture.json`, וטבלאות ה-BANT של שני הריפואים נבדקות זו מול זו בכל דחיפה.

## תוכן העניינים

- [מה יש בפנים](#מה-יש-בפנים)
- [מה הסקיל עושה](#מה-הסקיל-עושה)
  - [ראיות וציון](#ראיות-וציון)
  - [מה חסר, והשאלה הבאה](#מה-חסר-והשאלה-הבאה)
  - [ההמלצה, וההחלטה שלך](#ההמלצה-וההחלטה-שלך)
  - [העקרונות של הסקיל](#העקרונות-של-הסקיל)
- [איך מתחילים](#איך-מתחילים)
  - [התקנה ב-Claude Code](#התקנה-ב-claude-code)
  - [התקנה ב-Claude בדסקטופ ובדפדפן](#התקנה-ב-claude-בדסקטופ-ובדפדפן)
  - [יחד עם BizDev CBO](#יחד-עם-bizdev-cbo)
  - [למה לצפות בהרצה הראשונה](#למה-לצפות-בהרצה-הראשונה)
- [איך זה עובד](#איך-זה-עובד)
- [פיתוח](#פיתוח)
- [תודות](#תודות)
- [יצירת קשר](#יצירת-קשר)
- [רישיון](#רישיון)

## מה הסקיל עושה

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/the-score.png">
  <source media="(prefers-color-scheme: light)" srcset="assets/the-score-light.png">
  <img alt="" src="assets/the-score.png">
</picture>

### ראיות וציון

איפה הליד עומד בכל אחת מארבע האותיות. למייסד שיצא משיחה ורוצה לדעת מה באמת למד בה.

**מה הוא עושה:**
- רושם כל דבר שהלקוח אמר מול סימן מרשימה סגורה, לפי סוג הלקוח: לקוח קטן או ארגון גדול
- בודק ציטוט מול התמלול או הסיכום שממנו הוא נלקח, ודוחה ציטוט שלא מופיע שם
- נותן לכל אות רמה, מ"אין מידע" ועד משהו שהלקוח נתן
- מסמן אות שהלקוח ענה עליה בשלילה, ומסמן ראיה שעברו עליה יותר מ-60 יום. אף אחד מהסימונים לא מוריד ציון
- מציב את ההערכה שלך, מ-1 עד 5, ליד הסכום, ואומר כשהפער ביניהם גדול
- לא נותן ציון למשקיע או לשותף. מסגרת BANT נועדה ללקוחות

**מה צריך להביא:** תמלול, סיכום כתוב, או מה שנשאר לך בזיכרון מהשיחה, והאם הלקוח קטן או גדול.

**מה מקבלים:** שורה כמו `N3 A2 B0- T1`, סכום מתוך 12, ולכל אות הראיות שהיא נשענת עליהן.

**דוגמאות לבקשות:**
- "הנה התמלול של השיחה מאתמול. איפה הליד הזה עומד?"
- "תן ציון לשלושת הלידים הפתוחים שלי ושים אותם זה ליד זה."
- "הם אמרו שאין תקציב השנה. מה זה עושה לציון?"

| רמה | מה היא אומרת | דוגמה |
| --- | --- | --- |
| 0 | אין מידע | לא נרשמה שום ראיה לאות |
| 1 | השערה שלך | "רגולציה חדשה כנראה דוחפת אותם לפעול" |
| 2 | הלקוח אמר | "גם הכספים וגם ה-IT צריכים לאשר מערכת חדשה" |
| 3 | הלקוח נתן מספר, שם, תאריך או מעשה | "אנחנו מאבדים בערך שתים עשרה שעות בשבוע על הקלדה ידנית של תביעות" |

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/the-next-question.png">
  <source media="(prefers-color-scheme: light)" srcset="assets/the-next-question-light.png">
  <img alt="" src="assets/the-next-question.png">
</picture>

### מה חסר, והשאלה הבאה

מה לברר עכשיו, ואיך לשאול. למייסד שמכין את השיחה הבאה עם הליד.

**מה הוא עושה:**
- מציג את הסימנים שהלקוח עוד לא ענה עליהם, אות אחרי אות. השערה שלך לא סוגרת סימן
- שומר תשובה שלילית כתשובה. לקוח שאמר לא, לא נשאל שוב את אותו דבר
- בוחר את השאלה הבאה מבנק השאלות של המדריך, מהאות הנמוכה ביותר ומעלה, והצורך קודם
- מתאים את השאלה לסוג הלקוח: הגרסה של לקוח קטן או הגרסה של ארגון גדול
- בודק את הניסוח שלך לפני השימוש. "מה התקציב שלכם?" חוזר עם השאלה שהמדריך שואל במקומה
- מזכיר איך המדריך מנהל את השיחה: השאלות נשזרות בה, ולא נקראות כרשימה בסופה

**מה צריך להביא:** שום דבר חדש. הוא קורא את הראיות שכבר נרשמו.

**מה מקבלים:** שאלה אחת לשיחה הבאה, או שלוש לפני שיחה מלאה, ולכל אחת האות שהיא משרתת ומה תשובה תראה.

**דוגמאות לבקשות:**
- "מה לשאול אותם ביום חמישי?"
- "מה עוד חסר לפני שמדברים על הוכחת ערך?"
- "זו דרך טובה לשאול על התקציב?"

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/the-recommendation.png">
  <source media="(prefers-color-scheme: light)" srcset="assets/the-recommendation-light.png">
  <img alt="" src="assets/the-recommendation.png">
</picture>

### ההמלצה, וההחלטה שלך

כיוון לשקול, לא פסק דין. למייסד ששואל אם הליד שווה עוד זמן.

**מה הוא עושה:**
- קורא את ההמלצה מטבלה של ארבע שורות, לפי הסדר. שום מודל לא כותב אותה
- מתייחס לצורך כאל שער: סכום גבוה בלי צורך שנשמע מהלקוח לא מוביל להוכחת ערך
- מדפיס כל המלצה עם שלושה דברים: על מה היא נשענת, מה המנוע לא רואה, ושאלה חזרה אליך
- רושם את ההחלטה שלך ליד ההמלצה של אותו רגע, גם כשהחלטת נגדה
- נכשל בבדיקה העצמית שלו כשטקסט שמגיע אליך מנוסח כפסיקה
- כותב כרטיס לליד אחד, ולוח של כל הלידים. הסדר בלוח הוא לקריאה בלבד

**מה צריך להביא:** ההערכה שלך לליד, ובסוף ההחלטה שלך.

**מה מקבלים:** ההמלצה עם שלושת המלווים שלה, כרטיס לליד, וההחלטה שלך רשומה.

**דוגמאות לבקשות:**
- "להמשיך לרדוף אחרי הליד הזה?"
- "תן לי את הכרטיס של Acme."
- "אני הולך על הפיילוט בכל מקרה. תרשום את זה."

| מתי | הכיוון |
| --- | --- |
| הצורך נענה בשלילה, ושום צורך לא נשמע מהלקוח | לשקול לשחרר את הליד או לדחות אותו |
| שתי אותיות או יותר נענו בשלילה | אותו כיוון |
| סכום של 8 או יותר, צורך ברמה 2 או יותר, ושום דבר לא נענה בשלילה | יש בסיס לדבר על הוכחת ערך |
| כל מצב אחר | להעמיק בגילוי |

### העקרונות של הסקיל

- **קודם ראיון.** שאלות מבנק, החובה קודם, שלוש בכל פעם, ולכל שאלה הסיבה שלה.
- **ראיות, לא רשמים.** רמה באה מראיה שנרשמה. המודל לא אומר מספר שהמנוע לא הדפיס.
- **קוד לפני שיקול דעת.** רמות, סכומים, חוסרים, השאלה הבאה וההמלצה הם קוד, והכללים כתובים כנתונים.
- **המלצה בלבד.** מייסד בתחילת הדרך יכול לקבל את המילים של כלי כמילה האחרונה. הסקיל הזה בנוי כך שיישאר מקום לספק.
- **המייסד מחליט.** ההחלטה נרשמת כמו שהיא, גם כשהיא נגד הציון.
- **תיק מיזם אחד.** הסקיל קורא וכותב את אותו `venture.json` של הסקילים ב-BizDev CBO. ליד נרשם פעם אחת.

> ההוראות של הסוכן עצמו נמצאות בקובץ [`SKILL.md`](bant-qualification-coach/skills/bant-qualification-coach/SKILL.md), למי שסקרן.

## איך מתחילים

### התקנה ב-Claude Code

```text
/plugin marketplace add Nimrod-Zemel/bant-qualification-coach
/plugin install bant-qualification-coach@bant-qualification-coach
```

נדרש Python 3.9 ומעלה. אין חבילות להתקין.

### התקנה ב-Claude בדסקטופ ובדפדפן

עוד אין קובץ הפצה מוכן. בונים את קובץ הפלאגין מעותק של הריפו:

```bash
git clone https://github.com/Nimrod-Zemel/bant-qualification-coach
cd bant-qualification-coach/bant-qualification-coach
zip -r ../../bant-qualification-coach.plugin .
```

הפקודה כותבת את הקובץ `bant-qualification-coach.plugin` ליד העותק. מתקינים אותו ב-Claude כפלאגין. המנוע צריך שהרצת קוד תהיה מופעלת.

### יחד עם BizDev CBO

הסקיל עומד לבד, והוא עומד גם לצד עשרת הסקילים של [BizDev CBO](https://github.com/Nimrod-Zemel/bizdev-cbo). יש מייסדים שרוצים חלק אחד מה-CBO ויש שרוצים את כולו, ולכן כל ריפו שלם גם בלי השני. מי שמתקין את שניהם מקבל `venture.json` אחד: ליד שנרשם בסקיל שיחת המכירה הוא הליד שהסקיל הזה נותן לו ציון, וציון הביטחון של סיכום שיחה שם הוא ההערכה שהסקיל הזה מציב ליד הראיות.

### למה לצפות בהרצה הראשונה

- **שואלים במילים שלכם.** מספיק לכתוב "איפה הליד הזה עומד?" או "מה לשאול אותם עכשיו?". בעברית או באנגלית.
- **אם הוא שותק, קוראים לו בשם.** אם הסוכן עונה מידע כללי, כותבים "תשתמש בסקיל bant-qualification-coach".
- **הוא שואל לפני שהוא עונה.** לכל היותר שלוש שאלות בסבב, החובה קודם, ולכל שאלה הסיבה שלה.
- **הוא שומר קובץ.** מה שמספרים לו נכנס לקובץ `venture.json` בתיקיית העבודה: לידים, ומה שלקוחות אמרו. את הקובץ הזה לא מעלים לריפו ציבורי.
- **הוא לא מחליט במקומכם.** הוא מציג תמונה ושואל. כל תוצאה נגמרת במה שהקוד חישב ובמה שאף אחד לא אימת.

## איך זה עובד

| המודל | הקוד |
|---|---|
| מראיין אותך, בשפה שלך | בוחר את השאלות הבאות: החובה קודם, שלוש בסבב |
| קורא תמלול או סיכום, כנתונים | דוחה ציטוט שלא מופיע במקור שנאמר שהוא נלקח ממנו |
| מציע ראיה: סימן, והמילים של הלקוח | רושם אותה מול הרשימה הסגורה של הסימנים, ומחשב את הרמה של כל אות |
| מתאים את השאלה הבאה לליד הזה | בוחר את השאלה מבנק השאלות של המדריך, ובודק את הניסוח |
| מגיש את ההמלצה ככיוון לשקול | קורא את ההמלצה מטבלה, עם מה שהיא נשענת עליו ועם מה שהוא לא רואה |

לסקיל יש מנוע ב-Python, בספרייה הסטנדרטית בלבד, ולצידו הכללים, הטבלאות והשאלות בקובצי JSON. המודל לא כותב ציון. הוא מציע ראיות, והמנוע עושה את השאר.

<details>
<summary><b>מה המנוע מדפיס בפועל</b></summary>

הכרטיס של Acme Insurance, ליד מומצא מהטסטים, כפי שהקוד מדפיס אותו. שום מודל לא כתב בו מילה.

```console
$ python3 bant-qualification-coach/skills/bant-qualification-coach/scripts/bant.py card --lead L1 --state tests/fixtures/acme.json --today 2026-12-17 --lang he
# כרטיס BANT: Acme Insurance

סוג הלקוח: לקוח גדול, Enterprise

הציון: N3 A2 B0- T1. סכום: 6 מתוך 12.

| אות | רמה | על מה זה נשען | סימון |
| --- | --- | --- | --- |
| N, צורך | 3: הלקוח נתן: מספר, שם, תאריך או מעשה | הלקוח כימת את הכאב: שעות, כסף או סיכון |  |
| A, סמכות | 2: הלקוח אמר | מי עוד יושפע מהפתרון או מעורב בהחלטה |  |
| B, תקציב | 0: אין מידע | אין | הלקוח ענה בשלילה |
| T, לוח זמנים | 1: השערה של המייסד | למה דווקא עכשיו, ומה הטריגר |  |

## מה חסר

- צורך: הלקוח תיאר את הבעיה במילים שלו, ואיפה היא מורגשת (מגיע לרמה 2)
- צורך: איך הם מבצעים את התהליך היום, ומה ניסו שלא עבד (מגיע לרמה 2)
- צורך: מה קורה אצל הלקוח אם הבעיה לא נפתרת בחצי השנה הקרובה (מגיע לרמה 2)
- צורך: איזו מחלקה כואבת את הבעיה, ואם המשתמשים, בעלי העניין והתקציב יושבים באותה חטיבה (מגיע לרמה 2)
- סמכות: מי מחליט או מאשר, בשם או בתפקיד (מגיע לרמה 3)
- סמכות: אם יש ועדה או תהליך אישור פנימי, ומאיזה סכום (מגיע לרמה 2)
- סמכות: מה תהיה הצלחה עבור האלוף באופן אישי (מגיע לרמה 2)
- סמכות: מקבל ההחלטה השתתף בשיחה, או שהאלוף הכניס בעל עניין נוסף (מגיע לרמה 3)
- תקציב: איך מאושרים אצלם פתרונות טכנולוגיים חדשים, ומאיזה תקציב (מגיע לרמה 2)
- תקציב: על אילו פתרונות הם מוציאים כסף היום כדי לפתור את הבעיה (מגיע לרמה 2)
- תקציב: הוקצו משאבים להוכחת הערך: איש צוות, דאטה או זמן (מגיע לרמה 3)
- לוח זמנים: למה דווקא עכשיו, ומה הטריגר (מגיע לרמה 2)
- לוח זמנים: היעדים של הצוות לרבעון הקרוב, ואיך הפתרון מתחבר אליהם (מגיע לרמה 2)
- לוח זמנים: השלבים והזמנים של תהליך הרכש, ומעבר בין שנות תקציב (מגיע לרמה 2)
- לוח זמנים: אירוע קרוב עם תאריך: כנס, השקה או ביקורת (מגיע לרמה 3)
- לוח זמנים: סוכם צעד הבא עם תאריך (מגיע לרמה 3)

## מה הלקוח ענה בשלילה

- יש תקציב רכש מאושר. הלקוח: "There is no budget line for this before the next fiscal year."

## השאלה הבאה

איך פתרונות טכנולוגיים חדשים מאושרים אצלכם בדרך כלל? (תקציב חדשנות? מחלקתי? IT?)

האות: תקציב. תשובה תראה: איך מאושרים אצלם פתרונות טכנולוגיים חדשים, ומאיזה תקציב.

## ההמלצה

הכיוון שעולה מהראיות: להעמיק בגילוי לפני שמקדמים.

זו המלצה בלבד. היא נשענת רק על מה שנרשם כאן, וההחלטה שלך.

### מה המנוע לא רואה

- המנוע לא שמע את השיחה. הוא רואה רק את מה שנרשם.
- המנוע לא יודע אם מה שהלקוח אמר נכון, ואם זה נכון גם היום.
- המנוע לא מכיר את השוק שלך, את הקשר האישי עם הליד ואת מה שלא נאמר במילים.
- ציון נמוך יכול להיות ליד טוב שעוד לא נשאל, וציון גבוה יכול להיות לקוח מנומס.

שאלה אליך: מה ידוע לך על הליד הזה שהציון לא יודע?

## ההערכה וההחלטה שלך

ההערכה שלך: 4 מתוך 5. הראיות שנרשמו: 3 מתוך 5.

ההחלטה האחרונה שלך: מקדמים להוכחת ערך (2026-12-17).

## מה נבדק ומה לא

- חושב בקוד: רמה לכל אות, הסכום, הסימנים הפתוחים, השאלה הבאה וההמלצה. ציטוט שניתן לו מקור נבדק מול המקור.
- לא נבדק: אם מה שהלקוח אמר נכון, אם הליד יקנה, ומה שלא נרשם כאן. ההחלטה שלך.
```

</details>

<!-- stats:start -->
במספרים, כפי שהבנייה מדדה:

- למנוע 25 פקודות, ובבנק 7 שאלות ראיון, מתוכן 4 נשאלות לפני כל ציון.
- ברשימה הסגורה 19 סימני ראיה, ונכתבו 18 כללים כנתונים, במקום שבו המחבר יכול לקרוא ולשנות אותם.
- נקראו 2 מדריכי מקור, ולכל אחד מ-12 הסעיפים שלהם יש מקום.
- נכתבו 255 טסטים.
<!-- stats:end -->

התכנון: [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md). על מה הסקיל נשען: [docs/SOURCES.md](docs/SOURCES.md). מה המנוע עושה עם הקבצים שלכם, ומה המגבלות שלו: [SECURITY.md](SECURITY.md). מה נבדק בכל גרסה, ומה לא: [CHANGELOG.md](CHANGELOG.md).

## פיתוח

אין מה להתקין. מספיק Python 3.9 ומעלה.

```bash
git clone https://github.com/Nimrod-Zemel/bant-qualification-coach.git
cd bant-qualification-coach
python3 tools/build.py                              # copy the core into the skill, write the entry script and the numbers
python3 tools/guide.py --check                      # every section of every guide has its place in the skill
python3 -B -m unittest discover -s tests -t tests   # the test suite
```

רוב השינויים הם שינוי בסימן, בשורה של טבלת ההמלצות או בשאלה, וכל אלה כתובים ב-JSON:

1. עורכים טבלה בתיקייה `bant-qualification-coach/skills/bant-qualification-coach/data`, או טבלה משותפת בתיקייה `core`.
2. מריצים את שלוש הפקודות.
3. עושים commit. מערכת ה-CI חוזרת עליהן ב-Linux וב-macOS, עם Python 3.9 ועם Python 3.13, מריצה את הבדיקה העצמית של המנוע, מריצה את בדיקות המוטציה, ומשווה את טבלאות ה-BANT לאלה שב-BizDev CBO.

טבלאות ה-BANT מוחזקות בשני ריפואים. שינוי באחת מהן נעשה בשניהם, וכך רואים שהוא אכן נעשה:

```bash
git clone https://github.com/Nimrod-Zemel/bizdev-cbo.git ../bizdev-cbo
python3 tools/sync.py --check --other ../bizdev-cbo   # the shared tables are the same in both
python3 tools/sync.py --pull --other ../bizdev-cbo    # or copy them from there into this repository
```

המנוע רץ גם בלי מודל:

```bash
python3 bant-qualification-coach/skills/bant-qualification-coach/scripts/bant.py signs --lang he
python3 bant-qualification-coach/skills/bant-qualification-coach/scripts/bant.py score --lead L1 --state tests/fixtures/acme.json --lang he
python3 bant-qualification-coach/skills/bant-qualification-coach/scripts/bant.py ask --lead L1 --count 3 --state tests/fixtures/acme.json --lang he
```

```text
bant-qualification-coach/   the plugin
  skills/bant-qualification-coach/
    SKILL.md                the flow, as the model reads it
    data/                   the rules, the tables and the question bank, as JSON
    scripts/                the engine, standard library only
    references/             the method in one page
core/                       the code and the tables shared with BizDev CBO, copied in by the build
tools/                      build, guide coverage, mutation tests, the sync check, the picture generator
tests/                      unittest suite, and an invented example lead
evals/                      scenarios for a run with a model, written and not run
docs/                       architecture, sources, assumptions, releasing
docs/guides/                reading copies of the guides, all rights reserved
assets/                     the pictures of this page and their SVG sources
licenses/                   the license text of every source, unmodified
```

עוד: [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md), [docs/RELEASING.md](docs/RELEASING.md), [ROADMAP.md](ROADMAP.md).

## תודות

כל קרדיט ניתן על מה שבאמת הגיע מהמקור. חומר שעובד מפרויקט אחר, עם ה-commit ועם טקסט הרישיון שלו, רשום בקובץ [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md). רעיונות רשומים בקובץ [ACKNOWLEDGEMENTS.md](ACKNOWLEDGEMENTS.md).

- **התוכנית [Dan Launchpad](https://www.danlaunchpad.co.il/)**, אוניברסיטת תל אביב. המדריכים שהסקיל בנוי עליהם: מדריך המכירות, עם BANT לפי סוג הלקוח, ועמוד ה-BANT.
- **הקרן [lool ventures](https://github.com/lool-ventures/founder-skills)**, הריפו founder-skills. המבנה של הדף הזה.

## יצירת קשר

- **כלל שגוי, ובאגים:** [GitHub Issues](https://github.com/Nimrod-Zemel/bant-qualification-coach/issues)
- **בעיות אבטחה:** הדרך לדווח כתובה בקובץ [SECURITY.md](SECURITY.md)
- **התוכנית Dan Launchpad:** [danlaunchpad.co.il](https://www.danlaunchpad.co.il/)

## רישיון

הקוד והתיעוד ברישיון [Apache 2.0](LICENSE). המדריכים שבתיקייה [`docs/guides/`](docs/guides/README.md) אינם קוד פתוח: כל הזכויות שמורות.
