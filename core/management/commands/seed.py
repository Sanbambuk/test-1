from django.core.management.base import BaseCommand
from django.db import transaction

from core.models import (Category, CompanyInfo, Department, Partner, Product, ProductionCapability, Project,
                         ProjectPhoto, QualityStep, Service)
from core.placeholders import make_file

PHONE = "067-457-31-08"

PARTNERS = [
    ("GEOS", "geos", "Забудовник", "https://geos.ua/"),
    ("Інтергал-Буд", "intergal-bud", "Забудовник", "https://intergal-bud.com.ua"),
    ("DIM", "dim", "Забудовник", "https://dim-bud.ua/ru/projects"),
    ("WOG", "wog", "Замовник", "https://wog.ua"),
    ("Київміськбуд", "kyivmiskbud", "Замовник", "https://kmb.ua"),
    ("ДТЕК", "dtek", "Замовник", "https://dtek.com"),
    ("Київобленерго", "kyivoblenergo", "Замовник", "https://vsei.ua"),
]

# (назва, slug, забудовник або None, адреса, бейдж для об'єктів без забудовника)
PROJECTS = [
    ("ЖК AUROOM", "auroom", "geos", "Київ, вул. Паньківська, 20/82", ""),
    ("ЖК CARDINAL", "cardinal", "geos", "Київ, вул. Анрі Барбюса, 28А", ""),
    ("ЖК ALTER EGO", "alter-ego", "geos", "Київ, пров. Лабораторний, 7", ""),
    ("ЖК RICHMOND", "richmond", "geos", "Київ, вул. Івана Кудрі, 13", ""),
    ("ЖК FAMILY & FRIENDS", "family-and-friends", "geos", "Київ, вул. Новопольова, 2", ""),
    ("ЖК ADAMANT", "adamant", "geos", "Київ, вул. В. Липківського, 35", ""),
    ("ЖК MELODY PARK", "melody-park", "geos", "Київська обл., Бориспільський р-н, с. Проліски", ""),
    ("ЖК ARIA", "aria", "geos", "Київ, бульв. Дружби Народів, 13", ""),
    ("ЖК CITY HUB", "city-hub", "intergal-bud", "Київ, вул. Кудряшова (Мокра), 8-10", ""),
    ("ЖК МЕТРОПОЛІС", "metropolis", "dim", "Київ, вул. Академіка Заболотного, 1", ""),
    ("ЖК A136 HIGHLIGHT HOUSE", "a136-highlight-house", "dim", "Київ, вул. Антоновича, 136-138", ""),
    ("ЖК A52", "a52", "dim", "Київ, вул. Січових Стрільців, 52А / 52Д", ""),
    ("ЖК LUCKY LAND", "lucky-land", "dim", "Київ, вул. Берковецька, 6", ""),
    ("ЖК НОВИЙ АВТОГРАФ", "novyi-avtohraf", "dim", "Київ, вул. Св. Князя Романа Мстиславича, 26", ""),
    ("ЖК EDELDORF HILLS (Futura Hata)", "edeldorf-hills", None, "Київ, вул. Старонаводницька, 42-44", "Futura Hata"),
    ("ЖК SIGNATURE", "signature", None, "Київ, вул. Мечникова, 11а", "Преміум-об'єкт"),
]

# Персональні посилання на сторінки комплексів (перебивають сайт забудовника)
PROJECT_URLS = {
    "a136-highlight-house": "https://dim-bud.ua/project/a136-highlight-tower",
    "metropolis": "https://dim-bud.ua/project/metropolis",
    "a52": "https://dim-bud.ua/project/a52",
    "lucky-land": "https://dim-bud.ua/project/lucky-land-gotovi",
    "novyi-avtohraf": "https://dim-bud.ua/project/novij-avtograf",
    "auroom": "https://geos.ua/ru/project/auroom",
    "cardinal": "https://geos.ua/ru/project/cardinal",
    "alter-ego": "https://geos.ua/ru/project/alterego",
    "richmond": "https://geos.ua/ru/project/richmond",
    "family-and-friends": "https://geos.ua/ru/project/family-and-friends",
    "adamant": "https://geos.ua/ru/project/adamant",
    "melody-park": "https://geos.ua/ru/project/melody-park",
    "aria": "https://geos.ua/ru/project/aria",
    "city-hub": "https://intergal-bud.com.ua/projects/zhk-city-hub",
    "edeldorf-hills": "https://edeldorf.com.ua/ua",
    "signature": "https://signature.ua/",
}

WORKS = (
    "Електромонтажні роботи: силові мережі та освітлення\n"
    "Монтаж електрощитового обладнання та вузлів обліку\n"
    "Слабкострумові системи та заземлення\n"
    "Загальнобудівельні та оздоблювальні роботи\n"
    "Пусконалагоджувальні роботи та здача об'єкта"
)

SERVICES = [
    ("Проєктування", "Розробка проєктної та робочої документації якнайшвидше: від документів до технічного рішення.", "📐"),
    ("Виробничі роботи", "Власне виробництво обладнання: від виготовлення та компонування до фарбування.", "🏭"),
    ("Електромонтаж", "Монтаж обладнання та прокладання кабельних ліній у землі й по конструкціях — вигідно та в стислі строки.", "⚡"),
    ("Усе виконуємо самі", "Від проєкту до здачі об'єкта — власними силами, без субпідрядників і посередників.", "🤝"),
]

DEPARTMENTS = [
    ("Проєктний відділ", "proektnyi", "Інженери-проєктувальники розробляють документацію стадій П та Р, погоджують рішення із замовником та експлуатуючими організаціями.", "📐"),
    ("Електромонтажний відділ", "elektromontazhnyi", "Монтаж силових і освітлювальних мереж, щитів, заземлення, вузлів обліку. Власні бригади та облік до введення в експлуатацію.", "⚡"),
    ("Загальнобудівельний відділ", "zagalnobudivelnyi", "Монолітні та мурувальні роботи, фасади, внутрішнє оздоблення, благоустрій. Повний цикл — від фундаменту до даху.", "🏗"),
    ("Бухгалтерія", "bukhhalteriia", "Договори, рахунки, акти виконаних робіт і закриваючі документи. Звертайтеся щодо оплат і розрахунків.", "🧾"),
]

# контактні особи відділів: slug -> (ПІБ, телефон, e-mail)
DEPT_CONTACTS = {
    "proektnyi": ("Савчук Вікторія Ігорівна", "+380 66 226 50 02", "viktorijasavchyk@ukr.net"),
    "elektromontazhnyi": ("Андросюк Іван Володимирович", "+380 93 455 45 56", "Androsyukiv@ukr.net"),
    "bukhhalteriia": ("Наконечний Андрій Васильович", "+380 67 457 31 08", "konsensustm@ukr.net"),
}

CAPABILITIES = [
    ("Електрощитове обладнання", "Виготовлення ВРУ, ГРЩ, поверхових та квартирних щитів за проєктом замовника.",
     "ВРУ, ГРЩ, ЩО, ЩР\nМонтаж за схемою замовника\nМаркування та паспортизація\nВипробування перед відправкою"),
    ("Металоконструкції", "Кабельні лотки, опорні рами, закладні деталі, огородження, кронштейни.",
     "Різання та гнуття листа\nЗварювання та зачистка\nЦинкування / порошкове фарбування\nІндивідуальні розміри"),
    ("Вузли обліку", "Збирання щитів обліку електроенергії та комплектів під вимоги операторів мереж.",
     "Щити обліку на 1–3 фази\nТрансформаторне вмикання\nПломбування та акти\nКомплектація лічильниками"),
]

STEPS = [
    ("Вхідний контроль", "Перевірка матеріалів, комплектуючих і сертифікатів до запуску в роботу."),
    ("Контроль збирання", "Звірка з кресленням і схемою на кожному технологічному етапі."),
    ("Електричні випробування", "Перевірка ізоляції, безперервності ланцюгів і спрацювання захистів."),
    ("Фінальна приймання та паспорт", "Фото-фіксація, маркування, паспорт виробу та гарантійні зобов'язання."),
]

CATEGORIES = [
    ("Електрощитове обладнання", "electrical-panels"),
    ("Вузли обліку", "metering"),
    ("Металоконструкції", "metalwork"),
    ("Кабеленесучі системи", "cable-systems"),
]

PRODUCTS = [
    ("ВРУ-1 вводно-розподільний пристрій", "vru-1", "electrical-panels", "Для житлових та громадських будівель.",
     "Номінальний струм: до 630 А\nНапруга: 0,4 кВ\nСтупінь захисту: IP31/IP54\nКорпус: сталь з порошковим покриттям"),
    ("ГРЩ головний розподільний щит", "grshch", "electrical-panels", "Головний щит для багатоповерхових об'єктів.",
     "Номінальний струм: до 1600 А\nНапруга: 0,4 кВ\nСтупінь захисту: IP31\nСекції: за проєктом"),
    ("Поверховий щит ЩЕ", "floor-panel", "electrical-panels", "Щит для електрообліку та розподілу на поверсі.",
     "Кількість квартир: 2–8\nСтупінь захисту: IP54\nМонтаж: у нішу / накладний\nКомплектація: за схемою"),
    ("Щит обліку 3-фазний", "metering-3ph", "metering", "Щит для підключення до мереж електропостачання.",
     "Вмикання: пряме / трансформаторне\nСтруми: до 100 А (пряме)\nСтупінь захисту: IP54\nПломбування: так"),
    ("Вузол обліку ТП/КТП", "metering-tp", "metering", "Вузол обліку для трансформаторних підстанцій.",
     "Напруга: 0,4 / 10 кВ\nТрансформатори струму: за проєктом\nМонтаж: за вимогами оператора\nДокументація: комплект"),
    ("Кронштейни та опорні рами", "brackets", "metalwork", "Металоконструкції для кріплення обладнання.",
     "Матеріал: сталь Ст3\nПокриття: цинк / порошок\nРозміри: індивідуально\nЗварювання: механізоване"),
    ("Закладні деталі", "embedded-parts", "metalwork", "Для монолітних конструкцій.",
     "Матеріал: сталь\nТовщина: 4–20 мм\nПокриття: грунт / цинк\nЗа кресленнями замовника"),
    ("Кабельні лотки перфоровані", "cable-trays", "cable-systems", "Лотки та кришки для прокладання кабелю.",
     "Ширина: 50–600 мм\nВисота: 35–100 мм\nПокриття: гарячий цинк\nДовжина секції: 3 м"),
]


class Command(BaseCommand):
    help = "Наповнює базу початковими даними сайту (безпечно запускати повторно)."

    @transaction.atomic
    def handle(self, *args, **opts):
        info = CompanyInfo.objects.first() or CompanyInfo()
        # Реквізити з презентації/запиту замовника. Повторний seed повертає саме ці значення.
        info.name = "ТОВ «КОНСЕНСУС ТМ»"
        info.edrpou = "36448971"
        info.address = "03067, м. Київ, вул. Олекси Тихого, буд. 99"
        info.director = "Директор Дикун Олег Юрійович"
        info.vat_cert = "200100676"
        info.ipn = "364489710135"
        info.iban1, info.bank1 = "UA 48 300528 0000026005000027121", "АТ «ОТП БАНК»"
        info.iban2, info.bank2 = "UA603348510000000026002316655", "ПУМБ"
        info.work_hours = "Пн–Пт: 09:00–17:00"
        info.phone = PHONE
        info.email = "konsensustm@ukr.net"
        info.telegram = ""
        info.viber = ""
        info.save()

        # перейменування старих послуг, щоб не з'являлися дублі
        Service.objects.filter(title="Загальнобудівельні роботи").update(title="Виробничі роботи")
        Service.objects.filter(title="Постачання та сервіс").update(title="Усе виконуємо самі")
        for i, (title, desc, icon) in enumerate(SERVICES):
            Service.objects.update_or_create(title=title, defaults={"description": desc, "icon": icon, "order": i})

        pmap = {}
        for i, (name, slug, role, url) in enumerate(PARTNERS):
            pmap[slug], _ = Partner.objects.update_or_create(slug=slug, defaults={"name": name, "role": role, "website": url, "order": i})

        Project.objects.filter(slug="bc-m8").update(is_published=False)
        gallery = ["Фасад об'єкта", "Електромонтаж", "Інженерні мережі"]
        for i, (title, slug, dev, address, badge) in enumerate(PROJECTS):
            who = pmap[dev].name if dev else "партнером"
            p, created = Project.objects.update_or_create(slug=slug, defaults={
                "title": title, "address": address, "developer": pmap[dev] if dev else None, "badge": badge,
                "order": i, "is_published": True, "works": WORKS,
                "area": "уточнюється", "term": "уточнюється",
                "description": "Об'єкт реалізовано спільно із забудовником %s. Інженерні та будівельні роботи виконано силами «Консенсус ТМ»." % who if dev
                else "Преміальний об'єкт, на якому «Консенсус ТМ» виконувала інженерні та будівельні роботи.",
            })
            if slug in PROJECT_URLS and p.site_url != PROJECT_URLS[slug]:
                p.site_url = PROJECT_URLS[slug]
                p.save(update_fields=["site_url"])
            if not p.cover:
                name, f = make_file(title, address, 0, slug + ".jpg")
                p.cover.save(name, f, save=True)
            if not p.photos.exists():
                for j, cap in enumerate(gallery):
                    ph = ProjectPhoto(project=p, caption=cap, order=j)
                    name, f = make_file(title, cap, j + 1, "%s-%d.jpg" % (slug, j + 1))
                    ph.image.save(name, f, save=True)

        # колишній «Відділ постачання та сервісу» перетворюється на «Бухгалтерію» (запис не видаляється, а оновлюється)
        if not Department.objects.filter(slug="bukhhalteriia").exists():
            Department.objects.filter(slug="postachannia").update(slug="bukhhalteriia")
        for i, (name, slug, desc, icon) in enumerate(DEPARTMENTS):
            person, person_phone, person_email = DEPT_CONTACTS.get(slug, ("", PHONE, "konsensustm@ukr.net"))
            Department.objects.update_or_create(slug=slug, defaults={
                "name": name, "description": desc, "icon": icon, "order": i, "phone": person_phone, "contact_name": person,
                "email": person_email, "telegram": ""})

        for i, (title, desc, feats) in enumerate(CAPABILITIES):
            c, _ = ProductionCapability.objects.update_or_create(title=title, defaults={"description": desc, "features": feats, "order": i})
            if not c.image:
                name, f = make_file(title, "Власне виробництво", i, "prod-%d.jpg" % i)
                c.image.save(name, f, save=True)

        for i, (title, desc) in enumerate(STEPS):
            QualityStep.objects.update_or_create(title=title, defaults={"description": desc, "order": i})

        cmap = {}
        for i, (name, slug) in enumerate(CATEGORIES):
            cmap[slug], _ = Category.objects.update_or_create(slug=slug, defaults={"name": name, "order": i})

        for i, (title, slug, cat, desc, specs) in enumerate(PRODUCTS):
            pr, _ = Product.objects.update_or_create(slug=slug, defaults={
                "title": title, "category": cmap[cat], "description": desc, "specs": specs, "order": i, "is_published": True})
            if not pr.image:
                name, f = make_file(title, cmap[cat].name, i, slug + ".jpg")
                pr.image.save(name, f, save=True)

        self.stdout.write(self.style.SUCCESS("Початкові дані завантажено."))
