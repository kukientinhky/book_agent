"""
Generate a sample PDF document about Vietnamese literature for RAG testing.
The content covers multiple authors, books, and literary movements so the
RAG pipeline can chunk and retrieve diverse information.
"""
import os, sys

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, PROJECT_ROOT)

from fpdf import FPDF

OUTPUT = os.path.join(PROJECT_ROOT, "data", "test_vietnamese_literature.pdf")


def _ascii(text: str) -> str:
    """Replace Unicode punctuation with ASCII equivalents for core PDF fonts."""
    return (text
            .replace("\u2014", " - ")   # em-dash
            .replace("\u2013", "-")     # en-dash
            .replace("\u2018", "'")     # left single quote
            .replace("\u2019", "'")     # right single quote
            .replace("\u201C", '"')     # left double quote
            .replace("\u201D", '"')     # right double quote
            .replace("\u2026", "...")   # ellipsis
            )


class PDF(FPDF):
    """Custom PDF with header/footer."""

    def header(self):
        self.set_font("Helvetica", "B", 10)
        self.set_text_color(120, 120, 120)
        self.cell(0, 8, _ascii("Vietnamese Literature - Reference Guide"), align="C", new_x="LMARGIN", new_y="NEXT")
        self.line(10, self.get_y(), 200, self.get_y())
        self.ln(4)

    def footer(self):
        self.set_y(-15)
        self.set_font("Helvetica", "I", 8)
        self.set_text_color(160, 160, 160)
        self.cell(0, 10, f"Page {self.page_no()}/{{nb}}", align="C")

    # ── helpers ──────────────────────────────────────────────────────────
    def section_title(self, title: str):
        self.set_font("Helvetica", "B", 14)
        self.set_text_color(40, 40, 120)
        self.ln(4)
        self.cell(0, 10, _ascii(title), new_x="LMARGIN", new_y="NEXT")
        self.set_draw_color(40, 40, 120)
        self.line(10, self.get_y(), 80, self.get_y())
        self.ln(4)

    def sub_title(self, title: str):
        self.set_font("Helvetica", "B", 11)
        self.set_text_color(60, 60, 60)
        self.cell(0, 8, _ascii(title), new_x="LMARGIN", new_y="NEXT")
        self.ln(1)

    def body(self, text: str):
        self.set_font("Helvetica", "", 10)
        self.set_text_color(30, 30, 30)
        self.multi_cell(0, 5.5, _ascii(text))
        self.ln(2)


def build_pdf():
    pdf = PDF()
    pdf.alias_nb_pages()
    pdf.set_auto_page_break(auto=True, margin=20)

    # ── PAGE 1 — Overview ───────────────────────────────────────────────
    pdf.add_page()
    pdf.set_font("Helvetica", "B", 22)
    pdf.set_text_color(30, 30, 100)
    pdf.cell(0, 15, _ascii("Vietnamese Literature"), align="C", new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("Helvetica", "", 12)
    pdf.set_text_color(80, 80, 80)
    pdf.cell(0, 8, _ascii("A Comprehensive Guide for Education & Research"), align="C", new_x="LMARGIN", new_y="NEXT")
    pdf.ln(10)

    pdf.section_title("1. Overview of Vietnamese Literature")
    pdf.body(
        "Vietnamese literature spans over a thousand years, from oral folk traditions "
        "to modern novels and poetry. It is traditionally divided into three broad "
        "periods: medieval literature (10th-18th century), modern literature (early "
        "20th century onward), and contemporary literature (post-1975). The literary "
        "tradition reflects the country's complex history of Chinese influence, French "
        "colonialism, war, and reunification."
    )
    pdf.body(
        "Key themes that recur across Vietnamese literature include: national identity, "
        "resistance against foreign domination, the beauty of the Vietnamese landscape, "
        "love and sacrifice, social criticism, and the tension between tradition and "
        "modernity. Vietnamese literature is written in both chu Nom (the older "
        "character-based script) and chu Quoc ngu (the modern romanised script)."
    )

    # ── Nguyen Du & Truyen Kieu ─────────────────────────────────────────
    pdf.section_title("2. Nguyen Du and Truyen Kieu")
    pdf.sub_title("About the Author")
    pdf.body(
        "Nguyen Du (1766-1820) is widely regarded as Vietnam's greatest poet. Born in "
        "Ha Tinh province into a family of scholars and officials, he lived through "
        "the turbulent transition from the Le dynasty to the Nguyen dynasty. His "
        "masterpiece, Truyen Kieu (The Tale of Kieu), is a 3,254-line poem in luc bat "
        "(six-eight) metre — the traditional Vietnamese verse form."
    )
    pdf.sub_title("Synopsis of Truyen Kieu")
    pdf.body(
        "Truyen Kieu tells the tragic story of Thuy Kieu, a beautiful and talented young "
        "woman who sacrifices herself to save her family. Over fifteen years she endures "
        "slavery, forced prostitution, betrayal, and war, yet maintains her moral "
        "integrity. The poem explores the Buddhist concept of karma and fate, the "
        "Confucian virtue of filial piety, and the Daoist acceptance of destiny. It "
        "remains the most quoted work in Vietnamese culture and is studied in every "
        "school curriculum."
    )
    pdf.sub_title("Literary Significance")
    pdf.body(
        "Truyen Kieu elevated the Vietnamese vernacular language to a vehicle of high "
        "literary art. Nguyen Du's mastery of luc bat metre, his psychological depth, "
        "and his vivid imagery set a standard that has influenced every subsequent "
        "generation of Vietnamese writers. UNESCO recognised Nguyen Du as a World "
        "Cultural Celebrity in 2013."
    )

    # ── PAGE 2 — Modern Literature ──────────────────────────────────────
    pdf.add_page()
    pdf.section_title("3. Early Modern Literature (1930-1945)")
    pdf.sub_title("The Self-Reliance Literary Group (Tu Luc Van Doan)")
    pdf.body(
        "Founded in 1933 by Nhat Linh and Khai Hung, the Tu Luc Van Doan (Self-Reliance "
        "Literary Group) championed Western-influenced realism and romanticism. They "
        "published the influential journal Phong Hoa and later Ngay Nay. Their works "
        "addressed the clash between feudal traditions and modern aspirations, "
        "particularly women's rights and individual freedom."
    )

    pdf.sub_title("Vu Trong Phung — Master of Satire")
    pdf.body(
        "Vu Trong Phung (1912-1939) is Vietnam's greatest satirist. Despite dying at "
        "just 27, he left an extraordinary body of work including the novels 'So Do' "
        "(Dumb Luck, 1936) and 'Giong To' (Storm, 1936), as well as groundbreaking "
        "reportage like 'Ky Nghe Lay Tay' (The Industry of Marrying Europeans). "
        "'So Do' satirises the Westernisation fad in colonial Hanoi through the absurd "
        "rise of a street urchin who becomes a celebrity by sheer luck. The novel is "
        "a biting commentary on class, colonialism, and the superficiality of "
        "modernisation. It has been translated into multiple languages and remains one "
        "of the funniest and most incisive Vietnamese novels ever written."
    )

    pdf.sub_title("Nam Cao — Realism and Social Conscience")
    pdf.body(
        "Nam Cao (1915-1951) is considered the finest realist writer of pre-revolutionary "
        "Vietnam. His short story 'Chi Pheo' (1941) is one of the most celebrated works "
        "in Vietnamese literature. It tells the story of a peasant driven to alcoholism "
        "and violence by a corrupt feudal system, only to be destroyed when he dares to "
        "hope for redemption. 'Lao Hac' (Old Hac) is another masterpiece depicting the "
        "dignity of a poor farmer forced to sell his beloved dog. Nam Cao's works expose "
        "the brutal inequality of colonial Vietnamese society with unflinching honesty "
        "and deep compassion."
    )

    # ── PAGE 3 — War Literature ─────────────────────────────────────────
    pdf.add_page()
    pdf.section_title("4. War Literature")
    pdf.sub_title("Bao Ninh — The Sorrow of War")
    pdf.body(
        "Bao Ninh (born 1952) served in the Glorious 27th Youth Brigade during the "
        "Vietnam War. Of the 500 soldiers in his unit, he was one of only 10 survivors. "
        "His semi-autobiographical novel 'Noi Buon Chien Tranh' (The Sorrow of War, "
        "1991) broke with official war narratives by depicting the psychological trauma, "
        "loss, and moral ambiguity of combat. The novel uses a non-linear structure, "
        "shifting between wartime memories and the protagonist Kien's post-war struggles "
        "with PTSD. It won the Independent Foreign Fiction Prize in 1994 and has been "
        "translated into over 20 languages."
    )
    pdf.body(
        "The novel explores themes of memory and trauma: 'War was hell, and hell had "
        "no end. But in the midst of hell, beauty still existed — in friendship, in "
        "the landscape, in brief moments of peace.' Bao Ninh's work is essential reading "
        "for understanding the Vietnamese perspective on war and its aftermath."
    )

    pdf.sub_title("Duong Thu Huong — Beyond the Front Lines")
    pdf.body(
        "Duong Thu Huong (born 1947) volunteered for the front lines at age 20 and was "
        "one of three survivors from a youth brigade of 40. Her novel 'Tieu Thuyet Vo "
        "De' (Novel Without a Name, 1995) presents a raw, disillusioned view of the "
        "war. Her fearless criticism of the Communist Party led to her expulsion and "
        "imprisonment. She is considered one of Vietnam's most courageous literary voices."
    )

    # ── Children's Literature ───────────────────────────────────────────
    pdf.section_title("5. Children's Literature")
    pdf.sub_title("To Hoai — De Men Phieu Luu Ky")
    pdf.body(
        "To Hoai (1920-2014) wrote 'De Men Phieu Luu Ky' (The Adventures of a Cricket "
        "Named De Men) in 1941. This charming story follows a brave cricket on his "
        "journey through the insect world. It teaches children about courage, friendship, "
        "and humility. The book has been translated into over 40 languages and remains "
        "one of the best-loved Vietnamese children's books. To Hoai was awarded the "
        "Ho Chi Minh Prize for Literature and Art."
    )

    pdf.sub_title("Nguyen Nhat Anh — Beloved Contemporary Children's Author")
    pdf.body(
        "Nguyen Nhat Anh (born 1955 in Quang Nam) is Vietnam's most popular living "
        "author, with over 100 titles and millions of copies sold. His best-known works "
        "include 'Mat Biec' (Dreamy Eyes), 'Cho Toi Xin Mot Ve Di Tuoi Tho' (Give Me "
        "a Ticket to Childhood), 'Toi Thay Hoa Vang Tren Co Xanh' (I See Yellow "
        "Flowers on Green Grass), and 'Co Gai Den Tu Hom Qua' (The Girl Who Came "
        "From Yesterday). His novels capture the innocence of childhood, first love, "
        "and the beauty of rural Vietnam with warmth and gentle humour. 'Mat Biec' was "
        "adapted into a highly successful film in 2019. He received the ASEAN Literature "
        "Award in 2010."
    )

    # ── PAGE 4 — Poetry & Contemporary ──────────────────────────────────
    pdf.add_page()
    pdf.section_title("6. Poetry")
    pdf.sub_title("Ho Xuan Huong — The Queen of Nom Poetry")
    pdf.body(
        "Ho Xuan Huong (c. 1772-1822) is celebrated for her witty, subversive poetry "
        "written in chu Nom. Her poems employ brilliant double entendres — one meaning "
        "describes everyday objects or scenery while the other carries bold erotic or "
        "social commentary. She challenged Confucian patriarchy and championed women's "
        "voices centuries before the feminist movement. Her works include 'Banh Troi "
        "Nuoc' (The Floating Cake) and 'Qua Deo Ngang' (Crossing the Ngang Pass)."
    )

    pdf.sub_title("Xuan Dieu — The Prince of Love Poetry")
    pdf.body(
        "Xuan Dieu (1916-1985) is considered the greatest love poet in modern Vietnamese "
        "literature. His collection 'Tho Tho' (Poetry, 1938) introduced a new romanticism "
        "influenced by French Symbolism. Famous lines like 'Yeu la chet trong long mot "
        "it' (To love is to die a little inside) have become part of everyday Vietnamese "
        "speech. He later became a prominent revolutionary poet."
    )

    pdf.section_title("7. Contemporary Literature (Post-1986 Doi Moi)")
    pdf.body(
        "The Doi Moi (Renovation) policy of 1986 brought economic reform and gradually "
        "loosened cultural restrictions. A new generation of writers emerged, exploring "
        "previously taboo subjects: the psychological costs of war, corruption, "
        "urbanisation, sexuality, and existential alienation. Notable contemporary "
        "writers include Nguyen Huy Thiep, whose short stories like 'Tuong Ve Huu' "
        "(The General Retires, 1987) shocked the literary establishment with their "
        "frank depictions of post-war disillusionment."
    )
    pdf.body(
        "Pham Thi Hoai's 'Thien Su' (Crystal Messenger, 1988) used experimental "
        "narrative techniques to explore Hanoi's social landscape. Ho Anh Thai's "
        "novels blend magical realism with sharp social observation. The contemporary "
        "scene also includes a growing number of writers in the diaspora, who bring "
        "transnational perspectives to Vietnamese literature."
    )

    # ── PAGE 5 — Reading Recommendations ────────────────────────────────
    pdf.add_page()
    pdf.section_title("8. Recommended Reading List")
    pdf.body("The following books are essential for understanding Vietnamese literature:\n")

    books = [
        ("Truyen Kieu (The Tale of Kieu)", "Nguyen Du", "1820",
         "Epic poem — the cornerstone of Vietnamese literary culture."),
        ("So Do (Dumb Luck)", "Vu Trong Phung", "1936",
         "Satirical novel on colonialism and Westernisation in Hanoi."),
        ("Chi Pheo", "Nam Cao", "1941",
         "Short story — devastating portrait of feudal oppression."),
        ("De Men Phieu Luu Ky", "To Hoai", "1941",
         "Children's classic — adventure of a courageous cricket."),
        ("Noi Buon Chien Tranh (The Sorrow of War)", "Bao Ninh", "1991",
         "Anti-war novel — Vietnam War from the Vietnamese soldier's perspective."),
        ("Mat Biec (Dreamy Eyes)", "Nguyen Nhat Anh", "1990",
         "Coming-of-age story — unrequited love in rural Vietnam."),
        ("Vo Nhat (The Salvaged Wife)", "Kim Lan", "1954",
         "Short story — famine, survival, and unexpected tenderness."),
        ("Tuong Ve Huu (The General Retires)", "Nguyen Huy Thiep", "1987",
         "Short story — post-war disillusionment and generational conflict."),
        ("Toi Thay Hoa Vang Tren Co Xanh", "Nguyen Nhat Anh", "2010",
         "Novel — childhood nostalgia set in the Vietnamese countryside."),
        ("Dat Rung Phuong Nam", "Doan Gioi", "1957",
         "Adventure novel — a boy's journey through the Mekong Delta jungles."),
    ]

    for i, (title, author, year, desc) in enumerate(books, 1):
        pdf.set_font("Helvetica", "B", 10)
        pdf.set_text_color(40, 40, 120)
        pdf.cell(0, 6, _ascii(f"{i}. {title} - {author} ({year})"), new_x="LMARGIN", new_y="NEXT")
        pdf.set_font("Helvetica", "", 9)
        pdf.set_text_color(60, 60, 60)
        pdf.cell(0, 5, _ascii(f"   {desc}"), new_x="LMARGIN", new_y="NEXT")
        pdf.ln(2)

    # ── PAGE 6 — Glossary & Further Info ────────────────────────────────
    pdf.add_page()
    pdf.section_title("9. Glossary of Literary Terms")

    terms = [
        ("Luc bat", "Six-eight metre — the traditional Vietnamese poetic form with "
         "alternating lines of six and eight syllables. Used in folk songs and Truyen Kieu."),
        ("Chu Nom", "The pre-modern Vietnamese writing system based on Chinese characters, "
         "used from the 13th to early 20th century."),
        ("Chu Quoc ngu", "The modern romanised Vietnamese script developed by Portuguese "
         "missionaries in the 17th century and adopted nationally in the 20th century."),
        ("Tu Luc Van Doan", "The Self-Reliance Literary Group (1933-1943), which "
         "modernised Vietnamese fiction and championed individual freedom."),
        ("Doi Moi", "The Renovation policy launched in 1986 that brought economic reform "
         "and gradually opened cultural expression in Vietnam."),
        ("Hien thuc phe phan", "Critical realism — the literary movement led by writers "
         "like Nam Cao and Vu Trong Phung in the 1930s-40s exposing social injustice."),
    ]
    for term, definition in terms:
        pdf.sub_title(term)
        pdf.body(definition)

    pdf.section_title("10. About This Document")
    pdf.body(
        "This reference guide was created as sample test data for the BookWise AI "
        "education agent. It is designed to be uploaded via the Admin panel so the RAG "
        "(Retrieval-Augmented Generation) pipeline can chunk and embed the content into "
        "ChromaDB. After uploading, users can ask the chatbot questions such as: 'What "
        "is Truyen Kieu about?', 'Who is Bao Ninh?', 'What books should I read to "
        "understand Vietnamese war literature?', or 'Explain the Doi Moi literary "
        "movement.' The agent will retrieve relevant chunks from this document to "
        "compose informed answers."
    )

    # ── Save ────────────────────────────────────────────────────────────
    pdf.output(OUTPUT)
    print(f"✅ PDF created: {OUTPUT}")
    print(f"   Pages : {pdf.pages_count}")
    size_kb = os.path.getsize(OUTPUT) / 1024
    print(f"   Size  : {size_kb:.1f} KB")


if __name__ == "__main__":
    build_pdf()
