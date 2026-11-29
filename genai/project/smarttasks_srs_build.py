import html
E=html.escape
FR=[("FR-001","רישום משתמש","המערכת תאפשר יצירת חשבון חדש. שדות חובה:",["שם מלא","כתובת דוא\"ל","סיסמה"],None),
("FR-002","התחברות","המערכת תאפשר התחברות באמצעות:",["דוא\"ל","סיסמה"],"לאחר 5 ניסיונות התחברות כושלים החשבון יינעל למשך 15 דקות."),
("FR-003","יצירת משימה","משתמש רשום יוכל ליצור משימה הכוללת את השדות הבאים:","TABLE",None),
("FR-004","עריכת משימה","משתמש יוכל לערוך כל משימה שנוצרה על ידו. כל שדות המשימה יהיו ניתנים לעריכה.",[],None),
("FR-005","מחיקת משימה","משתמש יוכל למחוק משימה שנוצרה על ידו. המחיקה תדרוש אישור.",[],None),
("FR-006","סימון משימה כהושלמה","משתמש יוכל לשנות סטטוס משימה לאחד מהערכים הבאים:",["Open — משימה פתוחה","In Progress — משימה בביצוע","Completed — משימה הושלמה"],None),
("FR-007","חיפוש משימות","המערכת תאפשר חיפוש חופשי לפי:",["כותרת","תיאור","תגית"],None),
("FR-008","סינון משימות","המערכת תאפשר סינון לפי:",["סטטוס (Open / In Progress / Completed)","עדיפות (Low / Medium / High / Critical)","תאריך יעד"],None),
("FR-009","הזמנת חבר צוות","מנהל צוות יוכל להזמין משתמשים לצוות באמצעות כתובת דוא\"ל. המוזמן יקבל הודעת הזמנה.",[],None),
("FR-010","הקצאת משימה","מנהל צוות יוכל להקצות משימה למשתמש בצוות. המשתמש המוקצה יקבל התראה על ההקצאה.",[],None),
("FR-011","AI Priority Suggestion","המערכת תציע עדיפות למשימה באמצעות מודל AI בהתבסס על תוכן המשימה. ערכים אפשריים:",["Low","Medium","High","Critical"],"המשתמש יוכל לקבל או לדחות את ההמלצה ולקבוע עדיפות ידנית."),
("FR-012","AI Summary","המערכת תייצר סיכום אוטומטי של כלל המשימות הפתוחות באמצעות AI. הסיכום יכלול מספר משימות קריטיות, פתוחות ומשימות שתאריך יעדן קרוב.",[],None),
("FR-013","התראות","המערכת תשלח התראות במצבים הבאים:",["משימה חדשה נוצרה","משימה הוקצתה למשתמש","תאריך יעד קרוב"],None)]
NFR=[("NFR-001","Performance","ביצועים","זמן טעינת עמוד","עד 2 שניות","טעינת עמוד — עד 2 שניות בתנאי רשת רגילים."),
("NFR-002","Security","אבטחה","אחסון סיסמאות","מוצפן בלבד","הסיסמאות יאוחסנו באופן מוצפן (hashing). לא יאוחסנו סיסמאות בטקסט גלוי."),
("NFR-003","Availability","זמינות","Uptime שנתי","99.5%","זמינות מערכת של 99.5% לפחות (שנתית)."),
("NFR-004","Compatibility","תאימות","דפדפנים נתמכים","Chrome, Firefox, Edge, Safari","תמיכה בדפדפנים: Chrome, Firefox, Edge, Safari (גרסאות עדכניות).")]
US=[("US-001","הרשמה","Guest","create an account","I can use the system",["חובה להזין דוא\"ל תקין","חובה להזין סיסמה באורך 8 תווים לפחות","המשתמש מועבר למסך הבית לאחר הרשמה מוצלחת"],"FR-001",False),
("US-002","התחברות","Registered User","login","I can access my tasks",["התחברות מוצלחת עם פרטים תקינים","הודעת שגיאה ברורה עבור פרטים שגויים","נעילת חשבון לאחר 5 ניסיונות כושלים"],"FR-002",False),
("US-003","יצירת משימה","User","create a task","I can track my work",["כותרת הינה שדה חובה","תאריך יעד הינו שדה חובה","משימה נשמרת בהצלחה ומופיעה ברשימה"],"FR-003, FR-006",False),
("US-004","הקצאת משימה","Team Manager","assign tasks","team members can work on them",["ניתן לבחור משתמש קיים מרשימת חברי הצוות","המשתמש המוקצה מקבל התראה על ההקצאה"],"FR-010, FR-013",False),
("US-005","המלצת עדיפות באמצעות AI","User","AI to recommend a priority","I can better manage my workload",["המערכת מציגה המלצת עדיפות (Low / Medium / High / Critical)","המשתמש יכול לשנות את ההמלצה ידנית"],"FR-011",False),
("US-006","סיכום משימות באמצעות AI","Team Manager","AI to summarize open tasks","I can understand project status",["נוצר סיכום אוטומטי של המשימות הפתוחות","הסיכום כולל משימות קריטיות"],"FR-012",False),
("US-007","עריכת משימה","User","edit a task I created","its details stay up to date",["ניתן לערוך את כל שדות המשימה: כותרת, תיאור, תאריך יעד ועדיפות","השינויים נשמרים ומוצגים ברשימת המשימות","רק המשתמש שיצר את המשימה יכול לערוך אותה"],"FR-004",True),
("US-008","מחיקת משימה","User","delete a task I created","my task list stays relevant",["המחיקה דורשת אישור של המשתמש","לאחר מחיקה המשימה אינה מופיעה ברשימה","רק המשתמש שיצר את המשימה יכול למחוק אותה"],"FR-005",True),
("US-009","עדכון סטטוס משימה","User","update the status of a task","everyone can see the progress",["ניתן לבחור סטטוס: Open / In Progress / Completed","הסטטוס החדש נשמר ומוצג ברשימה","משימה שהושלמה אינה נספרת כמשימה פתוחה"],"FR-006",True),
("US-010","חיפוש משימות","User","search my tasks","I can quickly find a specific task",["החיפוש מתבצע בכותרת, בתיאור ובתגיות","החיפוש אינו תלוי באותיות גדולות או קטנות","כשאין תוצאות מוצגת הודעה מתאימה"],"FR-007",True),
("US-011","סינון משימות","User","filter my tasks","I can focus on what matters now",["ניתן לסנן לפי סטטוס, עדיפות ותאריך יעד","סינון לפי תאריך יעד מציג משימות שתאריך היעד שלהן עד התאריך שנבחר (כולל)","ניתן לשלב כמה מסננים יחד"],"FR-008",True),
("US-012","הזמנת חבר צוות","Team Manager","invite users to my team by email","we can work on tasks together",["ההזמנה נשלחת לכתובת דוא\"ל תקינה בלבד","המשתמש המוזמן מקבל הודעת הזמנה","משתמש שכבר חבר בצוות אינו נוסף פעם נוספת"],"FR-009, FR-013",True)]
WF=[("Login","מסך כניסה למערכת","""+----------------------------------+
| SmartTasks                       |
+----------------------------------+
Email
[___________________]
Password
[___________________]
[ Login ]
Forgot Password?
Create Account"""),
("Dashboard","לוח בקרה ראשי — רשימת משימות וסיכום AI","""+--------------------------------------------------+
| SmartTasks Dashboard                             |
+--------------------------------------------------+
[ Create Task ]
Search:
[_________________________]
----------------------------------------------------
| Task Name | Priority | Status | Due Date |
----------------------------------------------------
| Task A    | High     | Open   | 01/07    |
| Task B    | Medium   | Done   | 02/07    |
----------------------------------------------------
AI Summary
--------------------------------
3 Critical Tasks
5 Open Tasks
2 Tasks Due Today
--------------------------------"""),
("Create Task","מסך יצירת משימה חדשה עם המלצת AI לעדיפות","""+-------------------------------------+
| Create Task                         |
+-------------------------------------+
Title
[___________________]
Description
[___________________]
Due Date
[___/___/_____]
Priority
[Dropdown]
[Suggest Priority with AI]
Suggested Priority:
HIGH
[ Save ]"""),
("Team Management","מסך ניהול צוות — הזמנת משתמשים ורשימת חברים","""+------------------------------------+
| Team Management                    |
+------------------------------------+
Invite User
[__________________]
[ Send Invitation ]
-------------------------------------
Team Members
-------------------------------------
John Smith
Sarah Cohen
David Levi
-------------------------------------""")]
SCR=[("Login","FR-001, FR-002","US-001, US-002"),("Dashboard","FR-006, FR-007, FR-008, FR-012","US-006, US-009, US-010, US-011"),("Create Task","FR-003, FR-004, FR-005, FR-011","US-003, US-005, US-007, US-008"),("Team Management","FR-009, FR-010","US-004, US-012")]
def fr(f):
    i,t,x,items,after=f
    body=f'<p>{E(x)}</p>'
    if items=="TABLE":
        body+='<table><tr><th>שדה</th><th>סוג</th><th>הערות</th></tr><tr><td>כותרת</td><td>טקסט</td><td>שדה חובה</td></tr><tr><td>תיאור</td><td>טקסט חופשי</td><td>אופציונלי</td></tr><tr><td>תאריך יעד</td><td>תאריך</td><td>שדה חובה</td></tr><tr><td>עדיפות</td><td>רשימה נפתחת</td><td dir="ltr">Low / Medium / High / Critical</td></tr></table>'
    elif items: body+='<ul>'+''.join(f'<li>{E(a)}</li>' for a in items)+'</ul>'
    if after: body+=f'<p>{E(after)}</p>'
    return f'<div class="box"><span class="bd">{i}</span><h4>{E(t)}</h4>{body}</div>'
def us(u):
    i,t,role,want,so,ac,_,new=u
    return f'<div class="box us"><span class="bd g">{i}</span>{"<span class=nw>חדש בגרסה 1.1</span>" if new else ""}<h4>{E(t)}</h4><div class="st" dir="ltr">As a {E(role)}<br>I want {E(want)}<br>So that {E(so)}</div><h5>Acceptance Criteria</h5><div class="ac">'+''.join(f'<div>✓ {E(a)}</div>' for a in ac)+'</div></div>'
toc_fr=''.join(f'<li><span dir="ltr">{i}</span> – {E(t)}</li>' for i,t,*_ in FR)
toc_us=''.join(f'<li><span dir="ltr">{u[0]}</span> – {E(u[1])}</li>' for u in US)
H=f'''<!DOCTYPE html><html lang="he" dir="rtl"><head><meta charset="utf-8"><title>SmartTasks – Software Requirements Specification</title><style>
@font-face{{font-family:OS;src:url('file:///usr/share/fonts/truetype/google-fonts/ofl/opensans/OpenSans[wdth,wght].ttf')}}
@page{{size:A4;margin:18mm 17mm 18mm}}
body{{font-family:OS,Arial,sans-serif;color:#1e293b;font-size:11pt;line-height:1.55;margin:0}}
.cover{{height:255mm;display:flex;flex-direction:column;align-items:center;justify-content:center;text-align:center;page-break-after:always}}
.cover .lg{{font-size:34pt;font-weight:800;color:#2563eb;letter-spacing:-1px}}.cover .sub{{color:#64748b;font-style:italic;margin:6px 0 40px}}
.cover h1{{font-size:21pt;margin:0}}.cover h2{{font-size:19pt;margin:2px 0 14px}}.cover p{{max-width:150mm;color:#475569;font-size:10.5pt}}
.meta{{border-collapse:collapse;margin-top:34px;width:120mm;font-size:10pt}}.meta td{{border:1px solid #e2e8f0;padding:6px 10px;text-align:right}}.meta td:first-child{{font-weight:700;width:34mm}}.meta tr:nth-child(even) td{{background:#eff6ff}}
.cover hr{{width:170mm;border:0;border-top:2px solid #2563eb;margin-top:50px}}
h2.sec{{color:#2563eb;border-right:4px solid #2563eb;padding-right:10px;font-size:16pt;margin:0 0 14px}}
h3{{font-size:12.5pt;margin:18px 0 8px}}.pb{{page-break-before:always}}
.toc ol{{list-style:none;padding:0;margin:0}}.toc li{{padding:2px 0;font-size:10.5pt}}.toc .l1{{font-weight:700;margin-top:8px}}.toc .l2{{padding-right:16px}}.toc .l3{{padding-right:32px;color:#334155}}
table{{border-collapse:collapse;width:100%;font-size:10pt;margin:6px 0;break-inside:avoid}}th{{background:#2563eb;color:#fff;padding:6px 9px;text-align:right}}td{{border:1px solid #e2e8f0;padding:6px 9px}}tr:nth-child(even) td{{background:#f8fafc}}
.box{{border:1px solid #e2e8f0;border-right:4px solid #2563eb;border-radius:8px;padding:10px 14px 8px;margin:0 0 10px;break-inside:avoid;background:#fff}}
.box h4{{margin:4px 0 4px;font-size:11.5pt}}.box p{{margin:3px 0}}.box ul{{margin:3px 0;padding-right:20px}}
.bd{{background:#2563eb;color:#fff;font-size:8.5pt;font-weight:700;border-radius:4px;padding:1px 7px;float:left;direction:ltr}}.bd.g{{background:#047857}}
.nw{{background:#fef3c7;color:#92400e;font-size:8.5pt;font-weight:700;border-radius:4px;padding:1px 7px;float:left;margin-left:6px}}
.us{{border-right-color:#047857}}.st{{text-align:left;color:#334155;font-size:10.5pt;margin:4px 0}}.us h5{{margin:6px 0 4px;font-size:10.5pt}}
.ac{{background:#f0fdf4;border:1px solid #bbf7d0;border-radius:6px;padding:6px 10px;font-size:10.3pt}}
.nfr{{border-right-color:#f59e0b}}.nfr .bd{{background:#f59e0b}}
pre{{direction:ltr;text-align:left;background:#f8fafc;border:1px solid #e2e8f0;border-radius:6px;padding:10px 12px;font-size:9pt;line-height:1.35;margin:4px 0 14px;break-inside:avoid;font-family:"DejaVu Sans Mono",monospace}}
.wf h3{{color:#2563eb;margin-bottom:0}}.wf .d{{color:#2563eb;font-size:9.5pt;margin:0 0 4px}}
.note{{background:#eff6ff;border:1px solid #bfdbfe;border-radius:8px;padding:9px 13px;font-size:10pt;margin:8px 0 14px}}
</style></head><body>
<div class="cover"><div class="lg">SmartTasks</div><div class="sub">מערכת לניהול משימות חכמה</div>
<h1>Software Requirements Specification</h1><h2>מסמך אפיון מערכת</h2>
<p>מסמך זה מגדיר את הדרישות הפונקציונליות, הדרישות הלא-פונקציונליות, סיפורי המשתמש וממשקי המשתמש עבור מערכת SmartTasks — פלטפורמה לניהול משימות אישיות וצוותיות המשלבת יכולות בינה מלאכותית.</p>
<table class="meta"><tr><td>גרסה</td><td>1.1</td></tr><tr><td>סטטוס</td><td>Draft</td></tr><tr><td>מיועד ל</td><td>קורס CT-GENAI — פרויקט גמר</td></tr><tr><td>תחומי שימוש</td><td>בדיקות, RAG, Agents, BDD, GenAI, אוטומציה</td></tr></table><hr></div>
<div class="toc"><h2 class="sec">תוכן עניינים</h2><ol>
<li class="l1">1. Software Requirements Specification (SRS)</li><li class="l2">1.1 מבוא</li><li class="l3">1.1.1 מטרת המערכת</li><li class="l3">1.1.2 סוגי משתמשים</li><li class="l2">1.2 דרישות פונקציונליות</li></ol><ol class="l3x" style="padding-right:32px;list-style:none">{toc_fr}</ol>
<ol><li class="l2">1.3 דרישות לא פונקציונליות</li><li class="l1">2. User Stories</li></ol><ol style="padding-right:16px;list-style:none">{toc_us}</ol>
<ol><li class="l2">מיפוי User Stories לדרישות פונקציונליות</li><li class="l1">3. Wireframes / Mockups</li><li class="l2">Login · Dashboard · Create Task · Team Management</li><li class="l2">מיפוי מסכים לדרישות</li></ol>
<h3>היסטוריית גרסאות</h3><table><tr><th>גרסה</th><th>שינוי</th></tr><tr><td>1.0</td><td>גרסה ראשונה: 13 דרישות פונקציונליות, 4 לא פונקציונליות, 6 סיפורי משתמש ו-4 מסכים.</td></tr><tr><td>1.1</td><td>נוספו 6 סיפורי משתמש (US-007 – US-012) לדרישות שהיו קיימות: עריכה, מחיקה, סטטוס, חיפוש, סינון והזמנה לצוות. עודכנו טבלאות המיפוי.</td></tr></table></div>
<div class="pb"><h2 class="sec">1. Software Requirements Specification (SRS)</h2>
<h3>1.1 מבוא</h3><h3>1.1.1 מטרת המערכת</h3><p>מערכת SmartTasks מאפשרת למשתמשים לנהל משימות אישיות וצוותיות באמצעות יכולות בינה מלאכותית המסייעות בתעדוף, סיווג והפקת תובנות.</p>
<p>הפרויקט מתוכנן לשמש כבסיס לתרגילים מעשיים בתחומים הבאים: יצירת מקרי בדיקה, סקירת דרישות, RAG, Agents, BDD, ניתוח סיכונים, אוטומציה ותרגילי GenAI נוספים.</p>
<h3>1.1.2 סוגי משתמשים</h3><table><tr><th>סוג משתמש</th><th>תיאור</th></tr><tr><td dir="ltr" style="text-align:right">Guest</td><td>משתמש שאינו מחובר למערכת</td></tr><tr><td dir="ltr" style="text-align:right">User</td><td>משתמש רשום בעל גישה לניהול משימות אישיות</td></tr><tr><td dir="ltr" style="text-align:right">Team Manager</td><td>מנהל צוות עם הרשאות הקצאה והזמנת חברי צוות</td></tr><tr><td dir="ltr" style="text-align:right">System Administrator</td><td>מנהל מערכת עם גישה מלאה להגדרות ומשתמשים</td></tr></table>
<h3>1.2 דרישות פונקציונליות</h3>{''.join(fr(f) for f in FR)}
<h3>1.3 דרישות לא פונקציונליות</h3>{''.join(f'<div class="box nfr"><span class="bd">{a} {b}</span><p>{E(x)}</p></div>' for a,b,c,d,e,x in NFR)}
<table><tr><th>מזהה</th><th>קטגוריה</th><th>דרישה</th><th>ערך יעד</th></tr>{''.join(f'<tr><td dir="ltr" style="text-align:right">{a}</td><td>{c}</td><td>{d}</td><td>{e}</td></tr>' for a,b,c,d,e,x in NFR)}</table></div>
<div class="pb"><h2 class="sec">2. User Stories</h2><div class="note">גרסה 1.1 כוללת 12 סיפורי משתמש. בפרויקט הגמר כל סטודנט בוחר 5 מהם.</div>{''.join(us(u) for u in US)}
<h3>מיפוי User Stories לדרישות פונקציונליות</h3><table><tr><th>User Story</th><th>כותרת</th><th>דרישות מקושרות</th><th>תפקיד</th></tr>{''.join(f'<tr><td dir="ltr" style="text-align:right">{u[0]}</td><td>{E(u[1])}</td><td dir="ltr" style="text-align:right">{u[6]}</td><td dir="ltr" style="text-align:right">{u[2]}</td></tr>' for u in US)}</table></div>
<div class="pb wf"><h2 class="sec">3. Wireframes / Mockups</h2><p>להלן מבני מסכים ראשוניים (Low-Fidelity Wireframes) לממשק משתמש מערכת SmartTasks.</p>
{''.join(f'<h3 dir="ltr" style="text-align:right">{a}</h3><p class="d">{E(b)}</p><pre>{E(c)}</pre>' for a,b,c in WF)}
<h3>מיפוי מסכים לדרישות</h3><table><tr><th>מסך</th><th>דרישות פונקציונליות</th><th>User Stories</th></tr>{''.join(f'<tr><td dir="ltr" style="text-align:right">{a}</td><td dir="ltr" style="text-align:right">{b}</td><td dir="ltr" style="text-align:right">{c}</td></tr>' for a,b,c in SCR)}</table></div>
</body></html>'''
open('/tmp/srs/srs.html','w').write(H)
