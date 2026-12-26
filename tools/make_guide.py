"""Builds Guide.pdf. Needs: python -m pip install reportlab"""
from pathlib import Path
from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import KeepTogether, PageBreak, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

INK, MUTE, LINE, TINT = (colors.HexColor(x) for x in ("#1b2430", "#5a6675", "#ccd3db", "#eef3f8"))
W = 468
base = ParagraphStyle("b", fontName="Helvetica", fontSize=10.5, leading=15.5, textColor=INK, spaceAfter=7)
small = ParagraphStyle("s", parent=base, fontSize=9.3, leading=13, spaceAfter=0)
bold = ParagraphStyle("th", parent=small, fontName="Helvetica-Bold")
h1 = ParagraphStyle("h1", parent=base, fontName="Helvetica-Bold", fontSize=19, leading=24, spaceAfter=8)
h2 = ParagraphStyle("h2", parent=base, fontName="Helvetica-Bold", fontSize=12.5, leading=17, spaceBefore=9, spaceAfter=5)


def table(rows, widths, head=True):
    data = [[Paragraph(c, bold if head and i == 0 else small) for c in r] for i, r in enumerate(rows)]
    t = Table(data, widths, repeatRows=1 if head else 0)
    st = [("VALIGN", (0, 0), (-1, -1), "TOP"), ("LINEBELOW", (0, 0), (-1, -1), .5, LINE), ("LEFTPADDING", (0, 0), (-1, -1), 6),
          ("TOPPADDING", (0, 0), (-1, -1), 5), ("BOTTOMPADDING", (0, 0), (-1, -1), 6)]
    t.setStyle(TableStyle(st + ([("BACKGROUND", (0, 0), (-1, 0), TINT)] if head else [])))
    return [t, Spacer(1, 9)]


P = lambda t, s=base: Paragraph(t, s)
S = [
    P("How your consulting outreach works", h1),
    P("Claude finds people in consulting, writes each one a short email about something they did, and drafts your answers when "
      "they write back. You check the emails and have the conversations. The aim is coffee chats, then a few mentors."),
    P("What happens each weekday", h2),
    *table([["Step", "Who", "What"],
            ["1. Read", "Claude", "Reads replies first, so nobody who answered or said stop gets another email. Then sends "
             "yesterday's drafts, except any you deleted."],
            ["2. Find", "Script", "Searches the web for people at your target firms and cities. Removes partners, recruiters, "
             "students and people who have left."],
            ["3. Research", "Script", "Looks for one specific thing each person did."],
            ["4. Write", "Claude", "Writes the emails, follow-ups and answers to replies."],
            ["5. Check", "Script", "Finds the address and tests each email against the rules. A failed email is fixed or dropped."],
            ["6. Review", "You", "Open my/TODAY.md. Read the drafts in Gmail, change or delete any, and answer replies."]],
           [70, 55, W - 125]),
    P("Your part takes about 15 to 20 minutes. <b>Answer replies first.</b> A reply that waits two days often goes cold. If three "
      "replies wait more than 48 hours, new emails stop until you answer them."),
    P("What is automatic and what is not", h2),
    P("First emails and follow-ups are sent the next morning unless you delete the draft. Answers, thank-you notes and updates "
      "are never sent for you. Those are drafts for you to read, change and send."),
    P("It runs in Claude's cloud, so your computer can be off. To see your list, ask Claude \"What's waiting?\" or open my/TODAY.md in your private GitHub repo."),
    PageBreak(),
    P("How each email is built", h1),
    P("The rules come from a managing director who gets 30 student emails a week, with changes for people you want to learn "
      "from. The person and the facts below are invented."),
    *table([["Part of the email", "Rule"],
            ["Hi Ana,", "First name."],
            ["Moving from a marine biology lab to client work is a switch I'd like to understand. Lab results take months, and a "
             "client wants an answer on Friday.", "The first line only works for this person."],
            ["I study economics at NYU. I'm recruiting for summer 2028.", "Who you are, and when."],
            ["I tutored 14 students in statistics and cut a club's costs by 22%.", "Two or three things from your CV, each with a number."],
            ["If you ever want a student's view on something, I'm glad to give one.", "What you could do for them."],
            ["My resume is yours if you want it.", "Offered, never attached."],
            ["Did the lab help in your first year?", "They can answer yes or no."]],
           [W * .6, W * .4]),
    P("A first email never asks for a call, a coffee or a referral. The call comes after they answer."),
    P("After it is sent", h2),
    *table([["If they", "Then"],
            ["Say nothing", "A follow-up after 4 days and another 8 days later, in the same thread. Then it stops."],
            ["Answer", "A draft that thanks them, answers and asks for 20 minutes, with two times that suit you both."],
            ["Say \"not right now\"", "A draft that asks once for 20 minutes later on."],
            ["Say no or stop", "They are never contacted again."],
            ["Agree to a chat", "A one-page brief before it and a thank-you draft after it."]], [110, W - 110]),
    P("<b>Know your emails.</b> TODAY.md gives one line to know about each person. If they answer, they will expect you to know "
      "why you wrote."),
    PageBreak(),
    P("Calls, time zones and meeting in person", h1),
    P("Claude offers only times when you are free and the other person is at work, between 9:00 and 18:00 in their city."),
    *table([["Person in", "Their 9:00 to 11:00, in New York time", "In person"],
            ["New York or Boston", "The same time, 9:00 to 11:00", "Offered when you are in their city"],
            ["Singapore or Manila", "20:00 to 22:00 the evening before in winter, 21:00 to 23:00 in summer",
             "Offered during a trip you have told Claude about"]], [110, 220, W - 330]),
    P("Tell Claude when something changes. For example: \"I'm in Manila from 20 June to 15 August\" or \"I'm free on Tuesday "
      "evenings now.\""),
    P("Changing how it works", h2),
    P("Ask Claude in plain words, or edit <b>my/config.json</b> yourself."),
    *table([["Setting", "Starts at", "What it does"],
            ["emails_per_day", "20", "The daily total with follow-ups. It builds up: 5 a day in week 1, 10 in week 2, then this number."],
            ["target_cities, target_firms", "4 cities, all firms", "Who it looks for. The list of firms is in firms.json."],
            ["free_hours, trips", "Your answers", "When and where you can talk."],
            ["follow_up_days", "4, 8", "Days before each follow-up. One number means one follow-up."],
            ["auto_send", "true", "true sends the next morning. false leaves every draft to you."],
            ["max_per_office_per_week", "2", "Stops you writing to half an office at once."],
            ["bounce_stop_percent", "3", "Stops sending when too many addresses are wrong."],
            ["use_firm_pattern", "true", "Builds an address from the firm's usual format when lookups run out. false is safer and slower."]],
           [135, 88, W - 223]),
    P("To change how emails sound, edit <b>my/voice.md</b>. To change the rules, edit <b>RULES.md</b>."),
    PageBreak(),
    P("Using less of your Claude plan", h1),
    P("The target is under 5% of a session each day. That has to be measured on your account, because Anthropic does not publish "
      "exact limits for Pro. Read Settings &gt; Usage before and after the first three runs."),
    P("If it is too high, do these in order and measure after each one:"),
    *table([["Change", "Why it helps"],
            ["Set the routine to Sonnet", "It uses less of your plan than Opus."],
            ["Turn off connectors you don't use", "Each one can add text to every step."],
            ["Lower excerpt_words from 200 to 120", "Less to read about each person."],
            ["Lower emails_per_day to 12, then 8", "Less to read and write."],
            ["Shorten my/voice.md to one example", "It is read on every run."]], [200, W - 200]),
    P("Start a new chat for other questions. A long chat costs more with every message."),
    P("When something goes wrong", h2),
    *table([["You see", "Do this"],
            ["New emails are stopped: bounces", "Ask Claude which addresses failed. Say \"start again\" when you are happy."],
            ["No new people found", "The free search credits may be used up until next month. Or add firms or cities."],
            ["Nothing ran this morning", "Open claude.ai/code/routines, read the last run, then press Run now."],
            ["An email sounds wrong", "Tell Claude why. It saves the reason in voice.md."],
            ["You want to stop", "Say \"pause\"."]], [170, W - 170]),
    KeepTogether([P("Your data", h2),
                  P("Your contacts, emails and CV facts are in your private GitHub repo, which only you and Claude can open. Your CV file "
                    "stays on your computer. Your keys are never in the repo. Keep the repo private. Claude, GitHub, Composio, Gmail and the lookup tools see what they need "
                    "to do their part.")]),
]


def foot(c, d):
    c.setFont("Helvetica", 8.5)
    c.setFillColor(MUTE)
    c.drawRightString(letter[0] - 72, 40, f"{d.page}")


out = Path(__file__).resolve().parent.parent / "Guide.pdf"
SimpleDocTemplate(str(out), pagesize=letter, leftMargin=72, rightMargin=72, topMargin=60, bottomMargin=60,
                  title="How your consulting outreach works", author="").build(S, onFirstPage=foot, onLaterPages=foot)
print(out)
