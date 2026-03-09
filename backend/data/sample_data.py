"""
Sample dataset of Vietnamese books for the Book Education Information Agent.
Contains 8 carefully curated Vietnamese books with rich metadata for RAG and querying.
"""

SAMPLE_BOOKS = [
    {
        "title": "Truyện Kiều",
        "author": "Nguyễn Du",
        "genre": "Literature",
        "published_year": 1820,
        "publisher": "NXB Văn Học",
        "description": (
            "Truyện Kiều (The Tale of Kieu) is the most celebrated work of Vietnamese literature. "
            "Written by Nguyễn Du in the early 19th century, this 3,254-line poem in lục bát meter "
            "tells the tragic story of Thúy Kiều, a beautiful and talented young woman who sacrifices "
            "herself to save her family. The poem explores themes of fate, love, loyalty, and the "
            "conflict between duty and personal desire. It is considered a masterpiece of Vietnamese "
            "poetry and has had a profound influence on Vietnamese culture and language. The story "
            "follows Kiều through fifteen years of suffering, including being sold into prostitution, "
            "before she is eventually reunited with her first love, Kim Trọng."
        ),
        "language": "Vietnamese",
        "pages": 200,
        "isbn": "978-604-0-13456-7",
        "rating": 4.9,
        "price": 85000,
        "tags": "classic,poetry,Vietnamese literature,lục bát,romance,tragedy,Nguyễn Du",
        "author_bio": (
            "Nguyễn Du (1766–1820) was a Vietnamese poet and politician, widely regarded as the "
            "greatest poet of Vietnam. Born into an aristocratic family in Hà Tĩnh, he lived "
            "through a tumultuous period of Vietnamese history. His masterwork Truyện Kiều is "
            "considered the national poem of Vietnam. He was posthumously recognized as a UNESCO "
            "World Cultural Celebrity in 2013."
        ),
        "author_nationality": "Vietnamese",
        "author_birth_year": 1766,
        "author_notable_works": "Truyện Kiều, Thanh Hiên thi tập, Nam trung tạp ngâm",
    },
    {
        "title": "Dế Mèn Phiêu Lưu Ký",
        "author": "Tô Hoài",
        "genre": "Children",
        "published_year": 1941,
        "publisher": "NXB Kim Đồng",
        "description": (
            "Dế Mèn Phiêu Lưu Ký (Diary of a Cricket) is one of the most beloved Vietnamese "
            "children's novels. Written by Tô Hoài, it follows the adventures of Dế Mèn, a young "
            "cricket who starts out boastful and arrogant but learns humility and compassion through "
            "his journey across the insect world. The story teaches moral lessons about friendship, "
            "bravery, and personal growth. It has been translated into many languages and is a "
            "staple of Vietnamese childhood education. The vivid descriptions of nature and the "
            "insect kingdom make it both entertaining and educational."
        ),
        "language": "Vietnamese",
        "pages": 180,
        "isbn": "978-604-0-07892-3",
        "rating": 4.7,
        "price": 65000,
        "tags": "children,adventure,classic,insects,moral lessons,Tô Hoài,education",
        "author_bio": (
            "Tô Hoài (1920–2014), born Nguyễn Sen, was one of Vietnam's most prolific writers. "
            "He published over 160 works across various genres including novels, short stories, "
            "memoirs, and children's literature. He received the Ho Chi Minh Prize for Literature "
            "and Arts. His works often feature vivid depictions of Vietnamese rural life."
        ),
        "author_nationality": "Vietnamese",
        "author_birth_year": 1920,
        "author_notable_works": "Dế Mèn Phiêu Lưu Ký, Vợ Chồng A Phủ, O Chuột",
    },
    {
        "title": "Số Đỏ",
        "author": "Vũ Trọng Phụng",
        "genre": "Fiction",
        "published_year": 1936,
        "publisher": "NXB Văn Học",
        "description": (
            "Số Đỏ (Dumb Luck) is a satirical novel by Vũ Trọng Phụng, published in 1936. "
            "It tells the story of Xuân Tóc Đỏ (Red-Haired Xuan), a street-smart vagabond who "
            "rises to fame and fortune through a series of absurd and comic misadventures in "
            "1930s Hanoi society. The novel brilliantly satirizes the Westernization movement, "
            "social pretensions, and moral corruption of colonial Vietnamese urban life. "
            "It is considered one of the finest satirical novels in Vietnamese literature and "
            "remains remarkably relevant in its social commentary."
        ),
        "language": "Vietnamese",
        "pages": 280,
        "isbn": "978-604-0-09876-5",
        "rating": 4.6,
        "price": 78000,
        "tags": "satire,fiction,comedy,social criticism,colonial era,Hanoi,classic",
        "author_bio": (
            "Vũ Trọng Phụng (1912–1939) was a Vietnamese journalist and novelist known as "
            "'the king of reportage'. Despite dying at only 27 from tuberculosis, he produced "
            "an impressive body of work that sharply criticized Vietnamese society under French "
            "colonialism. His writing style combined realism with dark humor."
        ),
        "author_nationality": "Vietnamese",
        "author_birth_year": 1912,
        "author_notable_works": "Số Đỏ, Giông Tố, Vỡ Đê, Kỹ Nghệ Lấy Tây",
    },
    {
        "title": "Tắt Đèn",
        "author": "Ngô Tất Tố",
        "genre": "Fiction",
        "published_year": 1939,
        "publisher": "NXB Văn Học",
        "description": (
            "Tắt Đèn (When the Light's Put Out / Lights Out) is a realist novel by Ngô Tất Tố, "
            "first published in 1939. The story centers on Chị Dậu, a poor peasant woman in "
            "colonial Vietnam who desperately tries to pay her family's oppressive taxes. "
            "The novel powerfully depicts the exploitation and suffering of Vietnamese peasants "
            "under the colonial taxation system. Chị Dậu's courage and determination in the "
            "face of injustice have made her an iconic figure in Vietnamese literature. "
            "The novel is both a moving human story and a fierce indictment of colonial oppression."
        ),
        "language": "Vietnamese",
        "pages": 220,
        "isbn": "978-604-0-11234-5",
        "rating": 4.5,
        "price": 72000,
        "tags": "realism,social criticism,colonial era,poverty,peasant life,classic,protest",
        "author_bio": (
            "Ngô Tất Tố (1894–1954) was a Vietnamese journalist, writer, and scholar. "
            "He was deeply concerned with social injustice and the plight of Vietnamese peasants. "
            "His works are considered important contributions to the Vietnamese realist literary "
            "movement. He received the Ho Chi Minh Prize posthumously."
        ),
        "author_nationality": "Vietnamese",
        "author_birth_year": 1894,
        "author_notable_works": "Tắt Đèn, Lều Chõng, Việc Làng",
    },
    {
        "title": "Nỗi Buồn Chiến Tranh",
        "author": "Bảo Ninh",
        "genre": "Fiction",
        "published_year": 1990,
        "publisher": "NXB Hội Nhà Văn",
        "description": (
            "Nỗi Buồn Chiến Tranh (The Sorrow of War) is a groundbreaking novel by Bảo Ninh, "
            "first published in 1990. Based on the author's own experiences as a soldier in the "
            "Vietnam War, it tells the story of Kiên, a war veteran haunted by memories of "
            "combat and lost love. The novel broke new ground in Vietnamese literature by "
            "presenting war not as heroic glory but as profound human tragedy. Using a "
            "non-linear narrative structure, it weaves between past and present, battlefield "
            "and peacetime, creating a deeply moving exploration of loss, trauma, and memory. "
            "It has been translated into over 20 languages and is internationally acclaimed."
        ),
        "language": "Vietnamese",
        "pages": 300,
        "isbn": "978-604-0-14567-8",
        "rating": 4.8,
        "price": 95000,
        "tags": "war,Vietnam War,anti-war,trauma,love,memory,modern classic,international",
        "author_bio": (
            "Bảo Ninh (born 1952) is a Vietnamese author best known for his novel The Sorrow "
            "of War. He served in the Glorious 27th Youth Brigade during the Vietnam War, where "
            "only 10 of the 500 soldiers in his brigade survived. His novel won the Writers' "
            "Association Prize and has become one of the most important Vietnamese novels "
            "internationally."
        ),
        "author_nationality": "Vietnamese",
        "author_birth_year": 1952,
        "author_notable_works": "Nỗi Buồn Chiến Tranh, Trại Bảy Chú Lùn",
    },
    {
        "title": "Cho Tôi Xin Một Vé Đi Tuổi Thơ",
        "author": "Nguyễn Nhật Ánh",
        "genre": "Fiction",
        "published_year": 2008,
        "publisher": "NXB Trẻ",
        "description": (
            "Cho Tôi Xin Một Vé Đi Tuổi Thơ (Give Me a Ticket to Childhood) is a nostalgic "
            "novel by Nguyễn Nhật Ánh, Vietnam's most popular contemporary author. The story "
            "follows an 8-year-old boy and his friends as they navigate childhood in a "
            "Vietnamese neighborhood, filled with innocent adventures, first friendships, "
            "and the bittersweet process of growing up. Written with warmth and humor, the "
            "novel captures the universal experience of childhood while being distinctly "
            "Vietnamese. It became a massive bestseller in Vietnam and was adapted into "
            "a successful film."
        ),
        "language": "Vietnamese",
        "pages": 220,
        "isbn": "978-604-0-02345-6",
        "rating": 4.7,
        "price": 68000,
        "tags": "childhood,nostalgia,coming-of-age,bestseller,contemporary,film adaptation",
        "author_bio": (
            "Nguyễn Nhật Ánh (born 1955) is Vietnam's most beloved contemporary author, "
            "especially known for his novels about childhood and adolescence. He has published "
            "over 100 works and his books consistently top Vietnamese bestseller lists. He "
            "received the ASEAN Southeast Asian Writers Award in 2010."
        ),
        "author_nationality": "Vietnamese",
        "author_birth_year": 1955,
        "author_notable_works": "Cho Tôi Xin Một Vé Đi Tuổi Thơ, Mắt Biếc, Tôi Thấy Hoa Vàng Trên Cỏ Xanh",
    },
    {
        "title": "Nhật Ký Trong Tù",
        "author": "Hồ Chí Minh",
        "genre": "Poetry",
        "published_year": 1960,
        "publisher": "NXB Chính Trị Quốc Gia",
        "description": (
            "Nhật Ký Trong Tù (Prison Diary) is a collection of 133 poems written by Hồ Chí Minh "
            "during his imprisonment in China from 1942 to 1943. Written in classical Chinese "
            "poetry forms, these poems reflect on themes of imprisonment, freedom, nature, "
            "human resilience, and philosophical contemplation. Despite the harsh conditions "
            "of prison, the poems display remarkable optimism, wit, and literary skill. "
            "The collection is considered an important work of Vietnamese literature and "
            "provides insight into the author's character and worldview."
        ),
        "language": "Vietnamese",
        "pages": 150,
        "isbn": "978-604-0-05678-9",
        "rating": 4.6,
        "price": 55000,
        "tags": "poetry,prison,philosophy,history,classical Chinese,freedom,resilience",
        "author_bio": (
            "Hồ Chí Minh (1890–1969) was a Vietnamese revolutionary leader, politician, and "
            "writer. Beyond his political legacy, he was a skilled poet and essayist who wrote "
            "in Vietnamese, Chinese, and French. His literary works, especially the Prison Diary, "
            "are studied for their literary merit as well as historical significance."
        ),
        "author_nationality": "Vietnamese",
        "author_birth_year": 1890,
        "author_notable_works": "Nhật Ký Trong Tù, Tuyên Ngôn Độc Lập, Đường Kách Mệnh",
    },
    {
        "title": "Mắt Biếc",
        "author": "Nguyễn Nhật Ánh",
        "genre": "Fiction",
        "published_year": 2000,
        "publisher": "NXB Trẻ",
        "description": (
            "Mắt Biếc (Dreamy Eyes) is a poignant love story by Nguyễn Nhật Ánh. Set in a "
            "small Vietnamese village, it tells the story of Ngạn's lifelong, unrequited love "
            "for his childhood friend Hà Lan — the girl with the beautiful dreamy eyes. "
            "The novel follows them from childhood through adulthood, exploring themes of "
            "first love, rural vs urban life, sacrifice, and the pain of loving someone who "
            "cannot love you back. Its lyrical prose and emotional depth made it one of the "
            "most beloved Vietnamese novels of the 2000s. The 2019 film adaptation directed "
            "by Victor Vũ was a major box office hit."
        ),
        "language": "Vietnamese",
        "pages": 250,
        "isbn": "978-604-0-03456-7",
        "rating": 4.8,
        "price": 75000,
        "tags": "romance,unrequited love,coming-of-age,rural Vietnam,film adaptation,bestseller",
        "author_bio": (
            "Nguyễn Nhật Ánh (born 1955) is Vietnam's most beloved contemporary author, "
            "especially known for his novels about childhood and adolescence. He has published "
            "over 100 works and his books consistently top Vietnamese bestseller lists."
        ),
        "author_nationality": "Vietnamese",
        "author_birth_year": 1955,
        "author_notable_works": "Cho Tôi Xin Một Vé Đi Tuổi Thơ, Mắt Biếc, Tôi Thấy Hoa Vàng Trên Cỏ Xanh",
    },
]


SAMPLE_AUTHORS = [
    {
        "name": "Nguyễn Du",
        "bio": (
            "Nguyễn Du (1766–1820) was a Vietnamese poet and politician, widely regarded as the "
            "greatest poet of Vietnam. Born into an aristocratic family in Hà Tĩnh, he lived "
            "through a tumultuous period of Vietnamese history including the fall of the Lê dynasty "
            "and the rise of the Nguyễn dynasty. His masterwork Truyện Kiều (The Tale of Kieu) is "
            "considered the national poem of Vietnam. He was recognized as a UNESCO World Cultural "
            "Celebrity in 2013."
        ),
        "nationality": "Vietnamese",
        "birth_year": 1766,
        "notable_works": "Truyện Kiều, Thanh Hiên thi tập, Nam trung tạp ngâm",
    },
    {
        "name": "Tô Hoài",
        "bio": (
            "Tô Hoài (1920–2014), born Nguyễn Sen, was one of Vietnam's most prolific writers "
            "with over 160 published works. He received the Ho Chi Minh Prize for Literature and "
            "Arts. His most famous work, Dế Mèn Phiêu Lưu Ký, is a beloved children's classic."
        ),
        "nationality": "Vietnamese",
        "birth_year": 1920,
        "notable_works": "Dế Mèn Phiêu Lưu Ký, Vợ Chồng A Phủ, O Chuột",
    },
    {
        "name": "Vũ Trọng Phụng",
        "bio": (
            "Vũ Trọng Phụng (1912–1939) was a Vietnamese journalist and novelist known as 'the king "
            "of reportage'. Despite dying at only 27, he produced an impressive body of satirical "
            "works that sharply criticized Vietnamese society under French colonialism."
        ),
        "nationality": "Vietnamese",
        "birth_year": 1912,
        "notable_works": "Số Đỏ, Giông Tố, Vỡ Đê, Kỹ Nghệ Lấy Tây",
    },
    {
        "name": "Ngô Tất Tố",
        "bio": (
            "Ngô Tất Tố (1894–1954) was a Vietnamese journalist, writer, and scholar known for "
            "his social realism. He received the Ho Chi Minh Prize posthumously for his contributions "
            "to Vietnamese literature."
        ),
        "nationality": "Vietnamese",
        "birth_year": 1894,
        "notable_works": "Tắt Đèn, Lều Chõng, Việc Làng",
    },
    {
        "name": "Bảo Ninh",
        "bio": (
            "Bảo Ninh (born 1952) is a Vietnamese author and Vietnam War veteran. His novel "
            "The Sorrow of War is one of the most internationally acclaimed Vietnamese novels, "
            "translated into over 20 languages."
        ),
        "nationality": "Vietnamese",
        "birth_year": 1952,
        "notable_works": "Nỗi Buồn Chiến Tranh, Trại Bảy Chú Lùn",
    },
    {
        "name": "Nguyễn Nhật Ánh",
        "bio": (
            "Nguyễn Nhật Ánh (born 1955) is Vietnam's most popular contemporary author with over "
            "100 published works. He received the ASEAN Southeast Asian Writers Award in 2010. "
            "His books about childhood and adolescence are beloved across generations."
        ),
        "nationality": "Vietnamese",
        "birth_year": 1955,
        "notable_works": "Cho Tôi Xin Một Vé Đi Tuổi Thơ, Mắt Biếc, Tôi Thấy Hoa Vàng Trên Cỏ Xanh",
    },
    {
        "name": "Hồ Chí Minh",
        "bio": (
            "Hồ Chí Minh (1890–1969) was a Vietnamese revolutionary leader and writer. Beyond "
            "his political legacy, he was a skilled poet writing in Vietnamese, Chinese, and French. "
            "His Prison Diary is studied for both literary merit and historical significance."
        ),
        "nationality": "Vietnamese",
        "birth_year": 1890,
        "notable_works": "Nhật Ký Trong Tù, Tuyên Ngôn Độc Lập, Đường Kách Mệnh",
    },
]
