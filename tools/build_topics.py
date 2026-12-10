#!/usr/bin/env python3
"""Build why-outsource/<slug>.html and value-added/<slug>.html.

One "Learn more" page per card in homepage sections 06 (Why outsource to us)
and 07 (The value we add).

Run from the repo root:  python3 tools/build_topics.py
The shell (head, nav, contact band, footer) is taken from team/lisa.html, the
same way tools/build_services.py does it. Each page's lead is the card's own
sentence from the homepage. The rest explains the idea in general terms and
describes the firm only with facts the site already states (clerk / controller
/ CFO levels, the quarterly review, the 13-week forecast, the year-end CPA
package). Do not add prices, client names, software names or results.
"""
import html, json, os, re

from build_services import ROOT, SITE, SERVICES, footer_links, set_current

SVC = {s["slug"]: s["name"] for s in SERVICES}

GROUPS = [
 dict(dir="why-outsource", anchor="#why-outsource", nav="Why Outsource", crumb="Why outsource to us",
      back="All reasons to outsource", unit="Reason", aside="What it looks like", items=[

  dict(slug="lower-employment-cost", name="Lower total employment cost", h1=("Lower total", "employment cost."),
   title="Lower Accounting Employment Costs | Mandrell's CFO",
   desc="Outsource accounting to a Gainesville, FL firm and get CFO, controller, and accounting expertise without salaries, payroll taxes, benefits, and PTO.",
   lead="Access CFO, controller, and accounting expertise without carrying the full cost of salaries, payroll taxes, benefits, PTO, recruiting, training, and the rest of employee overhead.",
   why=["A full-time accounting hire costs more than the salary on the offer letter. Payroll taxes, benefits, paid time off, recruiting, training time and equipment all sit on top of it, and they keep running whether the workload that month is heavy or light.",
        "Most owner-operated businesses need CFO-level thinking a few hours a month, controller review every week, and transaction entry every day. Hiring a person for each level is rarely affordable. Hiring one person to cover all three usually means two of them get done poorly."],
   how=["With Mandrell's you carry one outsourced relationship, scoped to the work your business actually generates. The clerk, the controller and the CFO are on our payroll, not yours."],
   points=["No payroll taxes or benefits on accounting staff", "No recruiting or replacement cost when someone leaves",
           "No paid time off to cover", "Clerk, controller and CFO-level work in one engagement",
           "Scope set after a short intake"],
   related=["fractional-cfo", "bookkeeping-financial-reporting"]),

  dict(slug="multiple-levels-of-expertise", name="Multiple levels of expertise for one cost", h1=("Multiple levels of", "expertise for one cost."),
   title="A Full Accounting Team for One Cost | Mandrell's CFO",
   desc="One in-house hire brings one skill set. Our Gainesville, FL accounting firm brings CFO, controller, accounting, systems, and operational experience.",
   lead="Instead of hiring one person with one skill set, your company gains a team with CFO, controller, accounting, systems, and operational experience.",
   why=["Accounting is not one job. Entering bills, reconciling accounts, closing the month, reading the statements and deciding what to do about them are different skills, usually held by different people at different points in a career.",
        "When a business hires one accounting employee, that person is stretched across all of it. Either an experienced professional spends the day on data entry, or a junior one is asked for judgment calls nobody has trained them to make."],
   how=["We keep real bench depth: clerks, assistant controllers, controllers and CFO-level talent. We assign the right level to each piece of the work and adjust the mix as you grow."],
   points=["A clerk doing the entries", "A controller reviewing them", "A CFO on the strategic calls",
           "Systems and operational experience alongside the accounting", "The right level assigned to each task"],
   related=["controller-services-audits", "fractional-cfo"]),

  dict(slug="no-single-employee-dependency", name="No single-employee dependency", h1=("No single-employee", "dependency."),
   title="No Single-Employee Dependency in Accounting | Mandrell's CFO",
   desc="When one bookkeeper holds everything, a resignation or illness stops the books. Our Gainesville, FL accounting team gives your business built-in continuity.",
   lead="Critical accounting knowledge doesn't walk out the door when one employee resigns, takes vacation, becomes ill, or is terminated. Our team provides built-in continuity.",
   why=["In many small businesses one person knows how the books really work: which vendor gets paid when, where the logins are kept, how the month gets closed. That knowledge often lives in their head and nowhere else.",
        "The day that person resigns, gets sick or has to be let go, the business finds out how much depended on them. Bills go unpaid, invoices go unsent, and the owner is back in the books at night."],
   how=["With a team on your account, more than one person knows your business. You get a clerk doing the entries, a controller reviewing them and a CFO on the strategic calls. No single point of failure, and no scramble when someone takes a Friday off."],
   points=["More than one person who knows your books", "Work that keeps moving through vacations and illness",
           "No rebuild when a single employee leaves", "Review by someone other than the person who made the entry",
           "Continuity through turnover"],
   related=["bookkeeping-financial-reporting", "controller-services-audits"]),

  dict(slug="immediate-access-to-talent", name="Immediate access to experienced talent", h1=("Immediate access to", "experienced talent."),
   title="Experienced Controllers & CFOs, Ready Now | Mandrell's CFO",
   desc="Skip months of recruiting, interviewing, and training. Our Gainesville, FL accounting firm has experienced controllers and CFO-level professionals in place.",
   lead="Avoid months of recruiting, interviewing, onboarding, and training financial personnel — particularly experienced controllers and CFO-level professionals.",
   why=["Filling a senior accounting seat takes time: writing the posting, screening, interviewing, checking references, waiting out a notice period, then the months it takes a new hire to learn the business.",
        "During that stretch the work still has to be done, usually by the owner or by someone covering a job that is not theirs. And an owner who is not an accountant is being asked to judge whether a controller candidate is any good."],
   how=["Our team is already in place. Christina Mandrell, our CFO, brings more than 21 years of corporate accounting leadership, and the controllers, assistant controllers and clerks around her do this work every day."],
   points=["No job posting, no interviews, no notice period", "Controllers and CFO-level professionals already on the team",
           "An experienced group that already works together", "Starts with a short intake",
           "A call with Shane or Christina within a week if we're a fit"],
   related=["fractional-cfo", "controller-services-audits"]),

  dict(slug="scalable-accounting-resources", name="Scalable resources as the business changes", h1=("Scalable resources as", "the business changes."),
   title="Scalable Accounting Resources | Mandrell's CFO Services",
   desc="Accounting capacity that expands or contracts with growth, seasonality, acquisitions, and new locations, from an accounting firm in Gainesville, FL.",
   lead="Accounting capacity expands or contracts with growth, seasonality, acquisitions, new locations, or changing transaction volume — without continually hiring and laying off employees.",
   why=["Transaction volume does not hold still. A busy season, a new location, an acquisition or one large contract can double the invoices and bills in a month, and a slow stretch can cut them just as quickly.",
        "An in-house department is sized once, by headcount. It is either too small for the peaks or too large for the valleys, and the only ways to correct it are to hire or to lay off."],
   how=["We work with businesses from start-up to $30M in revenue, including multi-entity and multi-state operators. As your volume and complexity change, we adjust the level and amount of work on your account rather than asking you to change your headcount."],
   points=["More capacity in a busy season", "Less when volume drops", "Room for a new location, entity or state",
           "Support through an acquisition", "No hiring and laying off to keep pace"],
   related=["bookkeeping-financial-reporting", "payroll-processing"]),

  dict(slug="oversight-segregation-of-duties", name="Built-in oversight & segregation of duties", h1=("Built-in oversight &", "segregation of duties."),
   title="Segregation of Duties & Accounting Oversight | Mandrell's CFO",
   desc="Multiple levels of review and real segregation of duties from an accounting firm in Gainesville, FL, instead of financial access held by one employee.",
   lead="An outsourced team naturally provides multiple levels of review and accountability, rather than concentrating accounting functions and financial access in one or two employees.",
   why=["Segregation of duties means the person who records a transaction is not the only person who approves it, pays it and reconciles it. It is one of the oldest controls in accounting, and one of the hardest to achieve in a small office.",
        "When one employee enters the bills, cuts the checks and reconciles the bank account, nobody is positioned to catch a mistake, or something worse. Most small-business losses of this kind are found late for exactly that reason."],
   how=["On our team a clerk does the entries and a controller reviews them. Each quarter includes a controls and risk check, and where a review finds a gap we recommend the control changes that reduce errors, leakage and fraud exposure."],
   points=["Entries made by one person and reviewed by another", "Controller oversight of day-to-day accounting",
           "Approval processes and spending controls", "A quarterly controls and risk check",
           "Financial access not concentrated in one employee"],
   related=["controller-services-audits"]),

  dict(slug="independent-financial-perspective", name="Independent financial perspective", h1=("Independent financial", "perspective."),
   title="An Independent Financial Perspective | Mandrell's CFO",
   desc="An outside financial team spots inefficiencies, excess spending, weak controls, and margin problems. Fractional CFO services in Gainesville, Florida.",
   lead="An outside financial team can identify inefficiencies, excessive spending, weak controls, margin problems, and operational issues that internal employees may have grown accustomed to — or may be reluctant to challenge.",
   why=["People inside a business get used to how it runs. A cost that has always been there stops looking like a cost, and a process that has always been slow stops looking like a problem.",
        "Employees also have reasons to stay quiet. Questioning a manager's spending, or the way an owner has always done something, is hard to do from inside the organization."],
   how=["We see how many businesses operate, and we report to ownership. Our CFO work includes department-level efficiency analysis and control reviews that catch leaks before they cost you, and each quarter we go through budget versus actual with you in plain language."],
   points=["Department-level efficiency analysis", "Spending reviewed with fresh eyes", "Margin problems named early",
           "Control weaknesses found and reported", "Straight answers to ownership"],
   related=["fractional-cfo", "controller-services-audits"]),

  dict(slug="reduced-management-burden", name="Reduced management burden", h1=("Reduced management", "burden."),
   title="Outsourced Accounting Management | Mandrell's CFO Services",
   desc="Stop recruiting, training, and supervising accounting staff. Our Gainesville, FL firm manages the accounting function so you can manage your business.",
   lead="Ownership doesn't have to spend its time recruiting, training, supervising, replacing, and troubleshooting accounting personnel. We manage the accounting function so you can manage your business.",
   why=["Managing an accounting employee is a job of its own. Someone has to hire them, train them, check their work, cover for them and replace them when they leave.",
        "In an owner-operated business that someone is usually the owner, who would rather be with customers and crews, and who often has no practical way to tell whether the accounting work is being done well."],
   how=["We take on the function, not only the tasks. Supervision, review, training and coverage happen inside our team. What reaches you is the result: financial statements you can read and a regular conversation about what they mean."],
   points=["No accounting hires to recruit or replace", "No accounting staff to supervise day to day",
           "Review and training handled inside our team", "One relationship in place of several employees",
           "Your time back on the business"],
   related=["bookkeeping-financial-reporting", "human-resources"]),

  dict(slug="established-processes-best-practices", name="Established processes, systems & best practices", h1=("Established processes,", "systems & best practices."),
   title="Accounting Processes & Best Practices | Mandrell's CFO",
   desc="Benefit from accounting procedures developed across many businesses, not trial and error. Outsourced accounting department in Gainesville, Florida.",
   lead="You benefit from procedures and knowledge developed across many businesses, instead of building every accounting process internally through trial and error.",
   why=["Every accounting department needs the same set of working parts: how bills get approved, how the month gets closed, how payroll is checked, how records are kept. A business that builds these alone tends to learn each one from a mistake.",
        "A firm that does this work for many companies has already seen what goes wrong, and has a procedure for it."],
   how=["Our engagements run on a set rhythm. Day to day and week to week: AR, AP, deposits and payroll. Each month: reconciliations, journal entries and accruals, and financial statements. Each quarter: a strategic review. At year-end: a clean package for your CPA. Our controllers also review policies, procedures and systems against industry best practices."],
   points=["A defined daily, weekly, monthly, quarterly and year-end rhythm", "Standard procedures for AR, AP and payroll",
           "A consistent monthly close", "Policies and systems reviewed against best practices",
           "Documentation standards"],
   related=["controller-services-audits", "bookkeeping-financial-reporting"]),

  dict(slug="flexibility-without-payroll-commitment", name="Flexibility without a long-term payroll commitment", h1=("Flexibility without a", "long-term payroll commitment."),
   title="Financial Leadership Without the Payroll | Mandrell's CFO",
   desc="Bring in CFO and controller-level resources when you need them, without adding management positions to payroll. Fractional CFO in Gainesville, FL.",
   lead="Bring in higher-level financial resources when you need them, without permanently adding expensive management positions to payroll.",
   why=["Some of the most valuable financial work comes in bursts: a bank renewal, a pricing decision, a budget, a new location, an equipment purchase. Each needs senior judgment for a few weeks, not a permanent position.",
        "A full-time CFO or controller is a long-term commitment made to cover those moments. Many businesses decide they cannot justify it, and go without the advice."],
   how=["A fractional arrangement gives you CFO-level leadership without a full-time CFO on payroll. The same firm already runs your day-to-day accounting, so the strategic conversation starts from numbers we already know."],
   points=["CFO-level work when a decision calls for it", "Controller oversight without a controller salary",
           "No permanent management position added", "Senior help for budgets, financing and negotiations",
           "Built on books we already keep"],
   related=["fractional-cfo"]),

  dict(slug="coverage-without-redundant-staff", name="Coverage without paying for redundant employees", h1=("Coverage without paying", "for redundant employees."),
   title="Accounting Coverage Without Extra Staff | Mandrell's CFO",
   desc="Vacations, absences, turnover, deadlines, and workload peaks covered by our existing staff. Outsourced accounting department in Gainesville, Florida.",
   lead="An internal department needs enough people to cover vacations, absences, turnover, deadlines, and workload peaks. We provide that redundancy across our existing staff.",
   why=["Payroll still has to run the week your payroll person is out. Month-end still closes during flu season. To be covered, an in-house department needs a second person who can do each job, which means paying for capacity that sits idle most of the year.",
        "Most small businesses skip the backup and accept the risk. It works until the week it doesn't."],
   how=["Our team of ten provides the backup. Work on your account does not wait on one person's calendar, and deadlines for payroll, tax deposits and the monthly close are met whoever is out that week."],
   points=["Payroll and filings on time through vacations", "Month-end closed on schedule", "Coverage during turnover",
           "Extra hands at deadlines and workload peaks", "No second employee hired only as backup"],
   related=["payroll-processing", "sales-payroll-tax"]),

  dict(slug="specialized-accounting-knowledge", name="Easier access to specialized knowledge", h1=("Easier access to", "specialized knowledge."),
   title="Specialized Accounting Expertise on Call | Mandrell's CFO",
   desc="Cash flow forecasting, financial reporting, internal controls, job costing, and budgeting specialists from one accounting firm in Gainesville, Florida.",
   lead="A single controller or accounting manager is rarely equally strong in cash flow forecasting, financial reporting, systems implementation, internal controls, job costing, budgeting, and strategic analysis. Our team gives you specialists as needed.",
   why=["Accounting has specialties. The person who is excellent at a clean monthly close may never have built a cash forecast. Someone strong on internal controls may have little experience with job costing or with setting up a new system.",
        "A business with one accounting manager gets that person's strengths and lives with the gaps. The gaps tend to show up at the moment the business needs that exact skill."],
   how=["Across our team we cover eight disciplines, from bookkeeping and payroll to controller services, cash flow forecasting, HR and CFO-level strategy. When your business needs a particular skill, the person who has it is already part of your account's firm."],
   points=["Cash flow forecasting", "Financial reporting", "Internal controls", "Job costing",
           "Budgeting and strategic analysis"],
   related=["cash-flow-forecasting", "controller-services-audits"]),

  dict(slug="fixed-overhead-to-variable-cost", name="Fixed overhead becomes a variable cost", h1=("Fixed overhead becomes", "a variable cost."),
   title="Turn Fixed Accounting Overhead Variable | Mandrell's CFO",
   desc="Align accounting resources with what the business needs, not a department sized for peak. Outsourced accounting from a firm in Gainesville, Florida.",
   lead="Instead of maintaining a department sized for peak requirements year-round, align accounting resources far more closely with what the business actually needs.",
   why=["Salaried staff are a fixed cost. They cost the same in the slowest month as in the busiest, and a department has to be built for the busiest.",
        "For a seasonal or project-driven business, that means paying for peak capacity all year. The money is spent whether or not the work is there."],
   how=["An outsourced engagement follows the work. As transaction volume, entities or reporting needs change, the resources on your account change with them, so more of your accounting cost tracks what the business is actually doing."],
   points=["No department sized for the busiest month", "Resources matched to current volume",
           "A cost that follows the work", "Easier budgeting for the back office",
           "Room to add services as you grow"],
   related=["bookkeeping-financial-reporting", "cash-flow-forecasting"]),
 ]),

 dict(dir="value-added", anchor="#value-added", nav="Value Added", crumb="The value we add",
      back="All the value we add", unit="Value", aside="What's involved", items=[

  dict(slug="cfo-controller-oversight", name="Fractional CFO & controller oversight", h1=("Fractional CFO &", "controller oversight."),
   title="CFO & Controller Oversight for Your Books | Mandrell's CFO",
   desc="Experienced financial leadership without hiring full-time CFO and controller positions, from a family-owned accounting firm in Gainesville, Florida.",
   lead="Experienced financial leadership without the cost of hiring full-time CFO and controller positions.",
   why=["Bookkeeping records what happened. Oversight is the layer above it: a controller making sure the records are right, and a CFO deciding what they mean for the business.",
        "Many companies have the first layer and neither of the others. The books get entered, but nobody with the training to question them ever looks, and nobody turns them into a plan."],
   how=["A controller reviews the work a clerk enters. A typical engagement also includes a quarterly strategic review with the CFO: a controls and risk check, a rolling 13-week cash forecast, and budget versus actual in plain language."],
   points=["Controller review of day-to-day accounting", "A quarterly strategic review with the CFO",
           "A controls and risk check", "Budget versus actual in plain language",
           "Leadership from a CFO with 21+ years of corporate accounting experience"],
   related=["fractional-cfo", "controller-services-audits"]),

  dict(slug="cash-flow-management", name="Cash flow management & forecasting", h1=("Cash flow management", "& forecasting."),
   title="Cash Flow Management for Business Owners | Mandrell's CFO",
   desc="Proactive monitoring of cash requirements, anticipated shortages, and working capital needs from an accounting firm in Gainesville, Florida.",
   lead="Proactive monitoring of cash requirements, anticipated shortages, working capital needs, and future cash positions.",
   why=["Profit and cash are different things. A business can show a profit on paper and still be short for Friday's payroll, because customers pay late, deposits are due and inventory is bought ahead of the sale.",
        "Cash problems are rarely a surprise to the numbers. They are a surprise to the owner, because nobody was looking ahead."],
   how=["We monitor cash requirements, anticipated shortages, working capital needs and future cash positions, and each quarter we update a rolling 13-week cash forecast. A tight month becomes something you see coming while there is still time to act."],
   points=["A rolling 13-week cash forecast", "Early warning of shortages", "Collection-cycle analysis",
           "Vendor payment timing", "Working capital needs mapped ahead"],
   related=["cash-flow-forecasting"]),

  dict(slug="management-reporting-kpi-dashboards", name="Management reporting & KPI dashboards", h1=("Management reporting", "& KPI dashboards."),
   title="Management Reporting & KPI Dashboards | Mandrell's CFO",
   desc="Accounting data turned into understandable operational reports, trends, and KPI dashboards by a family-owned accounting firm in Gainesville, FL.",
   lead="Turning accounting data into understandable operational reports, trends, KPIs, and actionable management information.",
   why=["A standard set of financial statements answers the questions a bank or a tax preparer asks. It does not answer the questions an owner asks on a Monday morning: which crews are making money, whether collections are slowing, how this month compares with last year.",
        "Key performance indicators are the handful of numbers that answer those questions for your business. A dashboard puts them in one place so a trend is visible before it becomes a problem."],
   how=["We build business KPI dashboards as part of our CFO work, and the monthly close produces financial statements you can read. In the quarterly review we walk through the trends with ownership."],
   points=["Financial statements you can read", "Business KPI dashboards", "Trends over time, not one month alone",
           "Operational reports for the people running the work", "Numbers walked through with ownership"],
   related=["fractional-cfo", "bookkeeping-financial-reporting"]),

  dict(slug="budgeting-forecasting-variance-analysis", name="Budgeting, forecasting & variance analysis", h1=("Budgeting, forecasting", "& variance analysis."),
   title="Budgeting, Forecasting & Variance Analysis | Mandrell's CFO",
   desc="Operating budgets and forecasts, with actual performance measured against them to catch problems early. Fractional CFO services in Gainesville, FL.",
   lead="Developing operating budgets and forecasts, then measuring actual performance against expectations to catch problems early.",
   why=["A budget is the plan in numbers: what you expect to sell, what it should cost, and what should be left. A forecast updates that plan as the year unfolds.",
        "Variance analysis is the comparison between the plan and what actually happened. It is where the value is. A cost line running over budget in March is a small correction. The same overrun discovered in December is a bad year."],
   how=["Custom budgeting and forecasting is part of our fractional CFO work. Each quarter we review budget versus actual with ownership in plain language, so the conversation is about what to change."],
   points=["An operating budget built for your business", "Forecasts updated as the year unfolds",
           "Budget versus actual each quarter", "Variances explained in plain language",
           "Problems caught while they are small"],
   related=["fractional-cfo", "cash-flow-forecasting"]),

  dict(slug="job-costing-profitability", name="Job, project & department profitability", h1=("Job, project & department", "profitability."),
   title="Job Costing & Profitability Analysis | Mandrell's CFO",
   desc="Find which jobs, customers, service lines, and departments actually generate profit. Job costing from an accounting firm in Gainesville, Florida.",
   lead="Identifying which jobs, customers, service lines, locations, or departments are actually generating profit — and which are consuming it.",
   why=["A company can be profitable overall while some of its jobs lose money. Without job costing, the good work hides the bad, and the owner prices the next bid on a feeling.",
        "Job costing assigns labor, materials and overhead to the job, customer or department that used them. This matters most in the trades, where margins live in the details."],
   how=["Job costing is part of our bookkeeping and financial reporting, and our CFO work includes department-level efficiency analysis. We work with building services, specialty contractors, equipment dealers and other service-based businesses."],
   points=["Costs assigned to the job that incurred them", "Profit by customer, service line or location",
           "Department-level efficiency analysis", "Better information for pricing and bidding",
           "Losing work identified early"],
   related=["bookkeeping-financial-reporting", "fractional-cfo"]),

  dict(slug="process-workflow-optimization", name="Process & workflow optimization", h1=("Process & workflow", "optimization."),
   title="Accounting Process & Workflow Optimization | Mandrell's CFO",
   desc="We evaluate how financial information moves through your organization and remove inefficient, redundant, or poorly controlled processes. Gainesville, FL.",
   lead="Evaluating how financial information moves through the organization and eliminating inefficient, redundant, or poorly controlled processes.",
   why=["Financial information starts well before it reaches accounting: a work order in the field, a purchase at the counter, a timesheet, an approval. Each handoff is a place for delay, duplicate entry or a lost document.",
        "Processes tend to grow by addition. A step added years ago for a reason nobody remembers is still being done, and the month closes later because of it."],
   how=["Our controllers review policies, procedures and systems against industry best practices, and our CFO work looks at efficiency department by department. We then help put the changes in place, so information is entered once and approved by the right person."],
   points=["Review of how information reaches accounting", "Duplicate entry and redundant steps removed",
           "Clear approval paths", "Documented procedures", "A faster, cleaner monthly close"],
   related=["controller-services-audits"]),

  dict(slug="internal-controls", name="Internal controls & financial accountability", h1=("Internal controls &", "financial accountability."),
   title="Internal Controls & Financial Accountability | Mandrell's CFO",
   desc="Approval processes, segregation of duties, spending controls, and oversight that reduce errors, leakage, and fraud exposure. Gainesville, Florida.",
   lead="Approval processes, segregation of duties, spending controls, documentation standards, and management oversight that reduce errors, leakage, and fraud exposure.",
   why=["Internal controls are the rules that keep money and records safe: who can approve a purchase, who can sign a check, what paperwork a payment needs, who reviews the bank statement.",
        "Small businesses often run on trust in place of controls. Trust is a good thing, and it is not a control. Clear rules also protect honest employees, because nobody is left as the only person who could have made an error."],
   how=["Controller services include periodic internal reviews of policies, procedures and systems. Each quarter includes a controls and risk check, and we recommend the control changes that mitigate loss and reduce exposure."],
   points=["Approval processes", "Segregation of duties", "Spending controls", "Documentation standards",
           "A quarterly controls and risk check"],
   related=["controller-services-audits"]),

  dict(slug="working-capital-cash-conversion", name="Working capital & cash conversion", h1=("Working capital &", "cash conversion."),
   title="Working Capital & Cash Conversion | Mandrell's CFO Services",
   desc="Better timing and management of receivables, payables, purchasing, inventory, billing, and collections from an accounting firm in Gainesville, FL.",
   lead="Improving the timing and management of receivables, payables, purchasing, inventory, billing, collections, and everything else that moves cash.",
   why=["Working capital is the cash tied up in running the business: money customers owe you, inventory on the shelf, less what you owe suppliers. The cash conversion cycle is how long a dollar spent takes to come back as a dollar collected.",
        "Shortening that cycle frees cash without selling anything more. Invoicing the day a job finishes, following up on collections and timing vendor payments well can change a company's cash position."],
   how=["We run AR billing and collections and AP entry, approvals and payments as part of the daily and weekly work, and we analyze the collection cycle and vendor payment timing as part of cash flow forecasting."],
   points=["Prompt, accurate billing", "Active collections", "Vendor payments timed deliberately",
           "Collection-cycle analysis", "Purchasing and inventory viewed through cash"],
   related=["cash-flow-forecasting", "bookkeeping-financial-reporting"]),

  dict(slug="financial-systems-integration", name="Financial systems & technology integration", h1=("Financial systems &", "technology integration."),
   title="Financial Systems & Accounting Integration | Mandrell's CFO",
   desc="Connect accounting with field-service, CRM, payroll, banking, and expense systems to cut duplicate entry and improve data quality. Gainesville, FL.",
   lead="Connecting accounting with field-service, CRM, payroll, banking, expense management, and project management systems to cut duplicate entry and improve data quality.",
   why=["Most businesses run several systems that each hold a piece of the financial picture: one for scheduling and field work, one for customers, one for payroll, the bank, an expense tool. When they are not connected, people retype the same numbers from one into another.",
        "Every retyped number is a chance for an error, and every manual step slows the close. The reports are only as good as the data that reaches accounting."],
   how=["Our team brings systems and operational experience alongside the accounting. We look at how your systems feed the books and work to connect them, so information is entered once and flows through."],
   points=["Field-service and project systems tied to accounting", "Payroll and banking data that flows into the books",
           "Less duplicate entry", "Better data quality", "Reports you can trust sooner"],
   related=["bookkeeping-financial-reporting", "payroll-processing"]),

  dict(slug="strategic-decision-support", name="Strategic decision support", h1=("Strategic", "decision support."),
   title="Strategic Financial Decision Support | Mandrell's CFO",
   desc="Financial analysis for decisions on hiring, equipment, expansion, pricing, financing, and acquisitions. Fractional CFO services in Gainesville, Florida.",
   lead="Meaningful financial analysis for decisions on hiring, equipment purchases, expansion, pricing, financing, acquisitions, and other investments.",
   why=["The biggest decisions an owner makes are financial ones, whether or not they are treated that way: adding a crew, buying a truck, opening a location, raising prices, taking on debt, buying a competitor.",
        "Each can be modeled before the money is spent. What does the new hire need to produce to pay for itself? What does the loan payment do to cash in a slow month? Can the business absorb the decision if it goes wrong?"],
   how=["This is the core of fractional CFO work: financial roadmaps, budgeting and forecasting, and contract and banking negotiation, discussed with ownership in the quarterly strategic review. Because we run your day-to-day accounting, the analysis starts from numbers we already know."],
   points=["Analysis before a major hire or purchase", "Pricing and margin review", "Financing options compared",
           "Expansion and acquisition modeling", "A CFO in the room for the decision"],
   related=["fractional-cfo"]),

  dict(slug="scalable-accounting-infrastructure", name="Scalable accounting infrastructure", h1=("Scalable accounting", "infrastructure."),
   title="Scalable Accounting Infrastructure | Mandrell's CFO",
   desc="Processes, reporting, staffing structure, and systems that support your company as it grows. Outsourced accounting department in Gainesville, FL.",
   lead="Building the processes, reporting, staffing structure, and systems that support your company as it grows — without rebuilding the accounting department every few years.",
   why=["The accounting setup that works for a start-up strains as the company grows. The spreadsheet that tracked ten jobs cannot track a hundred, and the one-person office cannot close the books for three entities.",
        "Many growing companies rebuild their accounting several times, each time in a hurry and after something has already broken."],
   how=["We work with businesses from start-up to $30M in revenue, so the structure we put in place is built with the next stage in mind. We assign the right level of staff for the work and adjust as you grow."],
   points=["Processes that hold up at higher volume", "Reporting that grows with the business",
           "Staffing levels adjusted over time", "Support for multi-entity and multi-state operations",
           "No rebuild every few years"],
   related=["bookkeeping-financial-reporting", "controller-services-audits"]),

  dict(slug="accounting-department-management", name="Department management & staff support", h1=("Department management", "& staff support."),
   title="Accounting Department Management & Support | Mandrell's CFO",
   desc="We can manage, supplement, train, and oversee your existing accounting personnel. Controller and training services from a firm in Gainesville, FL.",
   lead="Rather than simply replacing an internal accounting department, we can manage, supplement, train, and provide oversight to your existing personnel.",
   why=["Outsourcing does not have to mean replacing people. Many businesses have a capable bookkeeper or office manager who knows the company well and needs support, review and room to grow.",
        "What is usually missing is the level above: someone to check the work, answer the hard questions, train on new procedures and step in when the workload spikes."],
   how=["We offer comprehensive training in accounting and HR for your in-house team, with controller oversight of the work. The goal is internal advancement, not dependence. We leave you stronger than we found you."],
   points=["Oversight of your existing accounting staff", "Training in accounting and HR",
           "Extra capacity when the workload spikes", "Procedures your team can run",
           "A path for internal advancement"],
   related=["staff-training-development", "controller-services-audits"]),

  dict(slug="cpa-tax-ready-books", name="CPA- and tax-ready books", h1=("CPA- and tax-ready", "books."),
   title="CPA-Ready, Tax-Ready Books at Year-End | Mandrell's CFO",
   desc="Cleaner year-end financials mean less cleanup for your CPA and fewer questions. Year-end accounting from a family-owned firm in Gainesville, Florida.",
   lead="Cleaner year-end financials mean less cleanup for the CPA, fewer questions, and potentially lower tax-preparation and accounting costs.",
   why=["Tax preparers work from the books they are handed. When those books arrive unreconciled, the CPA's first weeks go to cleanup, and that time is billed.",
        "Books kept clean all year change the conversation. The CPA can spend the time on tax planning and filing, with fewer questions back and forth."],
   how=["We work alongside your CPA. At year-end we package what they need to file: asset depreciation schedules, tie-outs and supporting workpapers, and 1099 and W-2 reconciliation. No scramble in February."],
   points=["Accounts reconciled every month", "Asset depreciation schedules",
           "Tie-outs and supporting workpapers", "1099 and W-2 reconciliation",
           "A clean package your CPA can file"],
   related=["bookkeeping-financial-reporting", "sales-payroll-tax"]),

  dict(slug="bank-lender-readiness", name="Bank & lender readiness", h1=("Bank & lender", "readiness."),
   title="Bank & Lender-Ready Financial Statements | Mandrell's CFO",
   desc="Financial statements, schedules, and forecasts kept in a format that makes lender conversations far easier. Accounting firm in Gainesville, Florida.",
   lead="Financial statements, schedules, forecasts, and supporting information maintained in a format that makes conversations with lenders far easier.",
   why=["Lenders ask for much the same things: current financial statements, schedules of receivables, payables and debt, and a forecast showing how the loan gets repaid.",
        "A business that has to assemble those from scratch loses weeks. Late or inconsistent numbers also make a lender less comfortable, whatever the business is actually worth."],
   how=["Monthly reconciliations and financial statements mean current numbers are on hand when you need them. Our CFO work adds forecasts and banking negotiation, so you go into the conversation prepared."],
   points=["Current financial statements on hand", "Supporting schedules kept up to date",
           "Forecasts a lender can follow", "Help with banking negotiation",
           "Faster answers to lender requests"],
   related=["fractional-cfo", "cash-flow-forecasting"]),
 ]),
]


def build():
    shell = open(os.path.join(ROOT, "team", "lisa.html"), encoding="utf-8").read()
    head_end = shell.index("</head>")
    main_a = shell.index('<section class="section bio-top">')
    main_b = shell.index('<section class="cta-band">')
    e = lambda s: html.escape(s, quote=False)
    seen = set()
    for g in GROUPS:
        items = g["items"]
        for s in items:
            assert 30 <= len(s["title"]) <= 65, (s["slug"], "title", len(s["title"]))
            assert 70 <= len(s["desc"]) <= 160, (s["slug"], "desc", len(s["desc"]))
            assert s["slug"] not in seen and all(r in SVC for r in s["related"]), s["slug"]
            seen.add(s["slug"])
        os.makedirs(os.path.join(ROOT, g["dir"]), exist_ok=True)
        for i, s in enumerate(items):
            url = f"{SITE}/{g['dir']}/{s['slug']}.html"
            head = shell[:head_end]
            head = re.sub(r"<title>.*?</title>", lambda m: f"<title>{e(s['title'])}</title>", head, flags=re.S)
            head = re.sub(r'<meta name="description" content="[^"]*" />',
                          lambda m: f'<meta name="description" content="{html.escape(s["desc"])}" />', head)
            head = re.sub(r'(<link rel="canonical" href=")[^"]*', r"\g<1>" + url, head)
            head = re.sub(r'(<meta property="og:url" content=")[^"]*', r"\g<1>" + url, head)
            for k, v in (("og:title", s["title"]), ("og:description", s["desc"]),
                         ("twitter:title", s["title"]), ("twitter:description", s["desc"])):
                attr = "property" if k.startswith("og") else "name"
                head = re.sub(rf'(<meta {attr}="{k}" content=")[^"]*', lambda m, v=v: m.group(1) + html.escape(v), head)
            ld = [{"@context": "https://schema.org", "@type": "WebPage", "name": s["name"],
                   "description": s["desc"], "url": url,
                   "isPartOf": {"@type": "WebSite", "name": "Mandrell's CFO Services", "url": SITE + "/"},
                   "about": {"@type": "AccountingService", "name": "Mandrell's CFO Services", "url": SITE + "/",
                             "telephone": "+1-352-248-0518",
                             "address": {"@type": "PostalAddress", "streetAddress": "235 South Main St, Suite W201",
                                         "addressLocality": "Gainesville", "addressRegion": "FL",
                                         "postalCode": "32601", "addressCountry": "US"}}},
                  {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
                      {"@type": "ListItem", "position": 1, "name": "Home", "item": SITE + "/"},
                      {"@type": "ListItem", "position": 2, "name": g["crumb"], "item": SITE + "/" + g["anchor"]},
                      {"@type": "ListItem", "position": 3, "name": s["name"], "item": url}]}]
            head += '<script type="application/ld+json">\n' + json.dumps(ld, indent=1, ensure_ascii=False) + "\n</script>\n"
            prev, nxt = items[i - 1], items[(i + 1) % len(items)]
            why = "\n".join(f"        <p>{e(x)}</p>" for x in s["why"])
            how = "\n".join(f"        <p>{e(x)}</p>" for x in s["how"])
            pts = "\n".join(f"          <li>{e(x)}</li>" for x in s["points"])
            rel = "\n".join(f'          <li><a href="../services/{r}.html">{e(SVC[r])} <span class="arrow">→</span></a></li>'
                            for r in s["related"])
            main = f'''<section class="section bio-top svc-page">
  <div class="wrap">
    <a href="../index.html{g["anchor"]}" class="back-link">← {g["back"]}</a>

    <div class="svc-eyebrow">{g["crumb"]} · {g["unit"]} {i + 1:02d} of {len(items):02d} · Accounting firm in Gainesville, Florida</div>
    <h1 class="bio-name reveal">{e(s["h1"][0])}<br/><em>{e(s["h1"][1])}</em></h1>
    <p class="svc-lead svc-lead--wide reveal">{e(s["lead"])}</p>

    <div class="svc-grid">
      <div class="svc-main reveal">
        <h2 class="svc-h">Why it matters</h2>
{why}
        <h2 class="svc-h">How we handle it</h2>
{how}
        <h2 class="svc-h">Related services</h2>
        <ul class="svc-related">
{rel}
        </ul>
      </div>
      <aside class="svc-aside reveal" aria-label="{g["aside"]}">
        <h2 class="svc-h">{g["aside"]}</h2>
        <ul>
{pts}
        </ul>
        <a class="btn btn-primary" href="../intake.html">Request an intake <span class="arrow">→</span></a>
      </aside>
    </div>

    <div class="bio-next">
      <a href="{prev['slug']}.html">← Previous · <span class="next-name">{e(prev['name'])}</span></a>
      <a href="{nxt['slug']}.html">Next · <span class="next-name">{e(nxt['name'])}</span> →</a>
    </div>
  </div>
</section>

'''
            doc = head + shell[head_end:main_a] + main + shell[main_b:]
            doc = footer_links(doc, "../services/")
            doc = set_current(doc, g["nav"])
            open(os.path.join(ROOT, g["dir"], s["slug"] + ".html"), "w", encoding="utf-8").write(doc)
        print(f"built {len(items)} pages in {g['dir']}/")


if __name__ == "__main__":
    build()
