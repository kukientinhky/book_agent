"""
Script to add more Vietnamese books to the database.
This expands the collection with additional classic and contemporary Vietnamese literature.
"""
import sys
import os
import logging

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Import config first to apply sqlite3 patch
import config  # noqa: F401

from observability.metrics import setup_logging
from ingestion.ingest import ingest_books_data
from agent.db_utils import insert_author_sync
from agent.vector_store import add_author_to_vector_store

setup_logging()
logger = logging.getLogger(__name__)

# Extended Vietnamese book dataset
ADDITIONAL_BOOKS = [
    {
        "title": "Lão Hạc",
        "author": "Nam Cao",
        "genre": "Fiction",
        "published_year": 1943,
        "publisher": "NXB Văn Học",
        "description": (
            "Lão Hạc is a poignant short story about an old man and his dog in a poor Vietnamese village. "
            "Nam Cao masterfully depicts the harsh realities of rural poverty and the dignity of simple people. "
            "The story follows Lão Hạc, a kind-hearted old man who lives alone with his beloved dog Cậu Vàng. "
            "When faced with unbearable poverty and illness, he makes the heart-wrenching decision to sell his "
            "only companion. The story explores themes of loneliness, poverty, human dignity, and the brutal "
            "choices imposed by economic hardship. It's considered one of the finest examples of Vietnamese "
            "realist literature and is widely taught in schools."
        ),
        "language": "Vietnamese",
        "pages": 45,
        "isbn": "978-604-0-11223-4",
        "rating": 4.8,
        "price": 35000,
        "tags": "short story,realism,poverty,classic,Nam Cao,rural life,tragedy",
    },
    {
        "title": "Chí Phèo",
        "author": "Nam Cao",
        "genre": "Fiction",
        "published_year": 1941,
        "publisher": "NXB Văn Học",
        "description": (
            "Chí Phèo is a powerful short story that depicts the degradation of a poor peasant in colonial Vietnam. "
            "The protagonist, Chí Phèo, is a village outcast who has descended into alcoholism and violence. "
            "Through his story, Nam Cao reveals how poverty, social injustice, and lack of opportunity can destroy "
            "a human being. The narrative shows Chí Phèo's brief moment of redemption through his love for Thị Nở, "
            "only to end in tragedy. The story is a scathing critique of feudal society and colonial oppression. "
            "It's renowned for its psychological depth and social realism."
        ),
        "language": "Vietnamese",
        "pages": 50,
        "isbn": "978-604-0-11224-1",
        "rating": 4.7,
        "price": 35000,
        "tags": "short story,realism,social criticism,classic,tragedy,colonial era",
    },
    {
        "title": "Vợ Nhặt",
        "author": "Kim Lân",
        "genre": "Fiction",
        "published_year": 1962,
        "publisher": "NXB Văn Học",
        "description": (
            "Vợ Nhặt (The Beggar's Wife) is a touching short story set during the great famine of 1945 in northern Vietnam. "
            "It tells the story of Tràng, a simple, deformed peasant who 'picks up' a starving young woman on the roadside "
            "and takes her home as his wife. Despite having no traditional wedding or ceremony, their relationship develops "
            "into genuine love and mutual care. The story beautifully illustrates how humanity and compassion can flourish "
            "even in the darkest times. Kim Lân's gentle, humane writing style makes this one of the most beloved stories "
            "in Vietnamese literature, teaching lessons about kindness, dignity, and love beyond appearances."
        ),
        "language": "Vietnamese",
        "pages": 35,
        "isbn": "978-604-0-12345-6",
        "rating": 4.9,
        "price": 30000,
        "tags": "short story,romance,famine,1945,humanism,classic,love story",
    },
    {
        "title": "Đất Rừng Phương Nam",
        "author": "Đoàn Giỏi",
        "genre": "Children",
        "published_year": 1957,
        "publisher": "NXB Kim Đồng",
        "description": (
            "Đất Rừng Phương Nam (The South Land) is an adventure novel for children set in the Mekong Delta. "
            "It follows the journey of a young boy named An who travels with his family to settle in the wilderness "
            "of southern Vietnam. The story vividly describes life in the delta region, including encounters with wildlife, "
            "building a new life in the forest, and the courage required to tame the wilderness. The novel celebrates "
            "the pioneering spirit, family bonds, and harmony with nature. It has captivated generations of Vietnamese "
            "children with its exciting adventures and rich descriptions of southern Vietnamese culture and landscape."
        ),
        "language": "Vietnamese",
        "pages": 250,
        "isbn": "978-604-0-08765-4",
        "rating": 4.8,
        "price": 72000,
        "tags": "children,adventure,Mekong Delta,nature,family,classic,southern Vietnam",
    },
    {
        "title": "Hai Đứa Trẻ",
        "author": "Thạch Lam",
        "genre": "Fiction",
        "published_year": 1937,
        "publisher": "NXB Văn Học",
        "description": (
            "Hai Đứa Trẻ (Two Children) is a realistic novella depicting the harsh lives of poor children in 1930s Hanoi. "
            "The story follows two orphans struggling to survive on the streets, facing hunger, cold, and exploitation. "
            "Thạch Lam's sensitive portrayal shows both the cruelty of urban poverty and the resilience of children. "
            "The work is noted for its social realism, psychological insight, and compassionate treatment of its subjects. "
            "It remains an important work for understanding the social conditions of colonial-era Vietnam and the impact "
            "of poverty on children."
        ),
        "language": "Vietnamese",
        "pages": 120,
        "isbn": "978-604-0-13579-2",
        "rating": 4.6,
        "price": 55000,
        "tags": "novella,realism,children,poverty,Hanoi,1930s,social issues",
    },
    {
        "title": "Tôi Thấy Hoa Vàng Trên Cỏ Xanh",
        "author": "Nguyễn Nhật Ánh",
        "genre": "Fiction",
        "published_year": 2010,
        "publisher": "NXB Trẻ",
        "description": (
            "Tôi Thấy Hoa Vàng Trên Cỏ Xanh (I See Yellow Flowers on the Green Grass) is a contemporary novel "
            "about childhood in rural Vietnam. Set in the 1980s, it tells the story of two brothers, Thiều and Tường, "
            "and their childhood friend, Mận. Through the eyes of the older brother Thiều, the novel explores themes "
            "of innocent love, sibling rivalry, family bonds, and growing up. The narrative beautifully captures the "
            "nostalgia of rural Vietnamese childhood with its simple joys and sorrows. The book was adapted into a "
            "successful film in 2015 and has become one of the most popular Vietnamese novels of the 21st century."
        ),
        "language": "Vietnamese",
        "pages": 368,
        "isbn": "978-604-1-00456-3",
        "rating": 4.7,
        "price": 95000,
        "tags": "contemporary,childhood,rural life,nostalgia,coming-of-age,bestseller,Nguyễn Nhật Ánh",
    },
    {
        "title": "Cô Gái Đến Từ Hôm Qua",
        "author": "Nguyễn Nhật Ánh",
        "genre": "Fiction",
        "published_year": 2016,
        "publisher": "NXB Trẻ",
        "description": (
            "Cô Gái Đến Từ Hôm Qua (The Girl From Yesterday) is a time-travel romance novel that blends reality with fantasy. "
            "The story follows Tĩnh, who meets a mysterious girl named Việt An who claims to come from the past. "
            "As their relationship develops, the novel explores themes of love, destiny, and the meaning of time. "
            "Nguyễn Nhật Ánh's signature gentle prose and philosophical reflections on life make this a thought-provoking "
            "read. The book became a bestseller and was adapted into a film. It appeals to both young adults and older "
            "readers with its blend of romance, mystery, and existential questions."
        ),
        "language": "Vietnamese",
        "pages": 456,
        "isbn": "978-604-1-01234-5",
        "rating": 4.6,
        "price": 108000,
        "tags": "contemporary,romance,time travel,fantasy,mystery,bestseller,young adult",
    },
    {
        "title": "Đời Thừa",
        "author": "Nam Cao",
        "genre": "Fiction",
        "published_year": 1939,
        "publisher": "NXB Văn Học",
        "description": (
            "Đời Thừa (Wasted Life) is a novel about a young intellectual's disillusionment in colonial Vietnam. "
            "The protagonist, a teacher named Hải, struggles with poverty, unemployment, and social injustice. "
            "The novel depicts his gradual descent into despair as he faces betrayal, failed love, and the harsh "
            "realities of a society that offers no place for educated but poor individuals. Nam Cao's powerful "
            "narrative exposes the contradictions of colonial education that creates intellectuals with no opportunities. "
            "The work is considered a masterpiece of Vietnamese realist literature and a scathing social critique."
        ),
        "language": "Vietnamese",
        "pages": 240,
        "isbn": "978-604-0-11456-7",
        "rating": 4.7,
        "price": 75000,
        "tags": "novel,realism,social criticism,intellectuals,colonial era,tragedy,Nam Cao",
    },
    {
        "title": "Vang Bóng Một Thời",
        "author": "Nguyễn Tuân",
        "genre": "Literature",
        "published_year": 1956,
        "publisher": "NXB Văn Học",
        "description": (
            "Vang Bóng Một Thời (Echoes of a Time) is a collection of essays and sketches by Nguyễn Tuân, "
            "one of Vietnam's most celebrated prose stylists. The work captures the essence of traditional Vietnamese "
            "culture, customs, and people through vivid, poetic descriptions. Nguyễn Tuân's unique writing style "
            "combines classical literary techniques with modern sensibilities. The book includes portraits of artisans, "
            "descriptions of traditional crafts, and meditations on Vietnamese identity. His prose is known for its "
            "rich vocabulary, rhythmic quality, and deep appreciation for Vietnamese cultural heritage."
        ),
        "language": "Vietnamese",
        "pages": 320,
        "isbn": "978-604-0-15678-9",
        "rating": 4.8,
        "price": 88000,
        "tags": "essays,culture,tradition,prose,heritage,classic,Nguyễn Tuân",
    },
    {
        "title": "Những Ngôi Sao Xa Xôi",
        "author": "Lê Minh Khuê",
        "genre": "Fiction",
        "published_year": 1997,
        "publisher": "NXB Phụ Nữ",
        "description": (
            "Những Ngôi Sao Xa Xôi (Distant Stars) is a collection of short stories about women during and after "
            "the Vietnam War. Lê Minh Khuê, who served as a young volunteer during the war, writes from personal "
            "experience about the lives of female soldiers, workers, and civilians. The stories explore themes of "
            "sacrifice, survival, love, and loss with remarkable honesty and emotional depth. Her spare, understated "
            "prose captures both the heroism and the hidden traumas of war. The collection is considered one of the "
            "most important works of Vietnamese literature about women's experiences in wartime."
        ),
        "language": "Vietnamese",
        "pages": 185,
        "isbn": "978-604-0-17890-1",
        "rating": 4.7,
        "price": 68000,
        "tags": "short stories,war,women,contemporary,Vietnam War,Lê Minh Khuê",
    },
    {
        "title": "Mùa Lạc",
        "author": "Nguyễn Khải",
        "genre": "Fiction",
        "published_year": 1982,
        "publisher": "NXB Hội Nhà Văn",
        "description": (
            "Mùa Lạc (Season of Falling Leaves) is a novel set in post-war Hanoi, following the life of a former "
            "soldier adjusting to civilian life. The protagonist struggles with memories of war, economic hardship, "
            "and changing social values. Nguyễn Khải's sensitive portrayal captures the psychological complexity of "
            "veterans and the challenges of rebuilding lives after conflict. The novel explores themes of identity, "
            "belonging, and the search for meaning in peacetime. It's noted for its honest depiction of post-war "
            "Vietnamese society and the inner lives of its characters."
        ),
        "language": "Vietnamese",
        "pages": 295,
        "isbn": "978-604-0-18901-2",
        "rating": 4.5,
        "price": 80000,
        "tags": "novel,post-war,Hanoi,veterans,social change,1980s,contemporary",
    },
    {
        "title": "Rừng Xà Nu",
        "author": "Nguyễn Trung Thành",
        "genre": "Fiction",
        "published_year": 1957,
        "publisher": "NXB Văn Học",
        "description": (
            "Rừng Xà Nu (Rosewood Forest) is a revolutionary novel set in the forests of northern Vietnam during "
            "the resistance against French colonialism. The story follows guerrilla fighters living and fighting in "
            "the forest, depicting their courage, hardships, and dedication to independence. The novel vividly describes "
            "the relationship between fighters and the forest environment, showing how they adapt to survive in harsh "
            "conditions. It's considered a classic of Vietnamese revolutionary literature, notable for its realistic "
            "portrayal of guerrilla warfare and the human dimensions of resistance fighters."
        ),
        "language": "Vietnamese",
        "pages": 380,
        "isbn": "978-604-0-19012-3",
        "rating": 4.6,
        "price": 92000,
        "tags": "novel,war,revolution,forest,resistance,historical,1950s",
    },
]

# Additional author information
ADDITIONAL_AUTHORS = [
    {
        "name": "Nam Cao",
        "bio": (
            "Nam Cao (1915-1951), pen name of Trần Hữu Tri, was one of Vietnam's greatest realist writers. "
            "Born in Hà Nam province, he grew up in poverty which deeply influenced his writing. His works "
            "focus on the lives of poor peasants and intellectuals, exposing social injustice with profound "
            "compassion and psychological insight. He died during the resistance war at age 36. His legacy "
            "includes some of Vietnamese literature's most powerful short stories and novels."
        ),
        "nationality": "Vietnamese",
        "birth_year": 1915,
        "notable_works": "Chí Phèo, Lão Hạc, Đời Thừa, Sống Mòn, Bà Hàng Xén",
    },
    {
        "name": "Kim Lân",
        "bio": (
            "Kim Lân (1920-2007), born Nguyễn Văn Tài, was a Vietnamese writer known for his humanistic short stories. "
            "He witnessed and wrote about the great famine of 1945, creating some of Vietnamese literature's most "
            "moving works about human suffering and resilience. His gentle, compassionate writing style and focus "
            "on ordinary people's dignity made him beloved by readers. He received the Ho Chi Minh Prize in 1996."
        ),
        "nationality": "Vietnamese",
        "birth_year": 1920,
        "notable_works": "Vợ Nhặt, Con Chó Xấu Xí, Làng, Nước Mắt",
    },
    {
        "name": "Đoàn Giỏi",
        "bio": (
            "Đoàn Giỏi (1925-1988) was a Vietnamese writer specializing in children's literature and novels about "
            "rural life. Born in Quảng Nam, he drew on his experiences of pioneering settlement in southern Vietnam "
            "for his most famous work, Đất Rừng Phương Nam. His writing celebrates the relationship between humans "
            "and nature, family values, and the pioneering spirit. His works remain popular with young readers."
        ),
        "nationality": "Vietnamese",
        "birth_year": 1925,
        "notable_works": "Đất Rừng Phương Nam, Truyện Tây Nguyên, Sông Hương Dậy Sóng",
    },
    {
        "name": "Thạch Lam",
        "bio": (
            "Thạch Lam (1910-1942), born Nguyễn Tường Lân, was a Vietnamese writer and painter. He was part of "
            "the Tự Lực Văn Đoàn (Self-Reliant Literary Group) which revolutionized Vietnamese literature in the 1930s. "
            "His works are known for their realism, psychological depth, and artistic prose style. He died young from "
            "tuberculosis but left behind a significant literary legacy including novels, short stories, and essays."
        ),
        "nationality": "Vietnamese",
        "birth_year": 1910,
        "notable_works": "Hai Đứa Trẻ, Nhà Mẹ Lê, Gió Lạnh Đầu Mùa, Nắng Trong Vườn",
    },
    {
        "name": "Nguyễn Tuân",
        "bio": (
            "Nguyễn Tuân (1910-1987) was a Vietnamese writer celebrated as a master prose stylist. His writing "
            "preserves and celebrates traditional Vietnamese culture, crafts, and values with unmatched literary "
            "artistry. He developed a unique style that blends classical Vietnamese and modern language, creating "
            "prose that is both poetic and accessible. He received the Ho Chi Minh Prize and is studied for his "
            "contributions to Vietnamese prose literature."
        ),
        "nationality": "Vietnamese",
        "birth_year": 1910,
        "notable_works": "Vang Bóng Một Thời, Một Chuyến Đi, Người Lái Đò Sông Đà",
    },
    {
        "name": "Lê Minh Khuê",
        "bio": (
            "Lê Minh Khuê (born 1949) is a contemporary Vietnamese writer known for her war stories written from "
            "a woman's perspective. She volunteered during the Vietnam War at age 15 and draws on her experiences "
            "to write about women's roles and trauma. Her spare, powerful prose has earned international recognition, "
            "with translations in many languages. She continues to write and advocate for literary freedom in Vietnam."
        ),
        "nationality": "Vietnamese",
        "birth_year": 1949,
        "notable_works": "Những Ngôi Sao Xa Xôi, Nơi Không Có Bóng Tối, Chiếc Thuyền Ngoài Xa",
    },
    {
        "name": "Nguyễn Khải",
        "bio": (
            "Nguyễn Khải (1930-2008) was a Vietnamese novelist and short story writer. Born in Hanoi, he participated "
            "in the resistance war and later focused on writing about post-war life in northern Vietnam. His works "
            "explore the psychological and social challenges of peacetime, urbanization, and changing values. "
            "He was known for his sophisticated narrative techniques and psychological realism."
        ),
        "nationality": "Vietnamese",
        "birth_year": 1930,
        "notable_works": "Mùa Lạc, Ngày Xưa Có Một Chuyện Tình, Bến Không Chồng",
    },
    {
        "name": "Nguyễn Trung Thành",
        "bio": (
            "Nguyễn Trung Thành (1923-1992) was a Vietnamese writer and journalist who wrote about the resistance "
            "wars. His novel Rừng Xà Nu became a classic of Vietnamese revolutionary literature. He combined "
            "journalistic accuracy with literary artistry to document the lives of resistance fighters. His works "
            "are valued for their realistic portrayal of guerrilla warfare and dedication to national independence."
        ),
        "nationality": "Vietnamese",
        "birth_year": 1923,
        "notable_works": "Rừng Xà Nu, Đường Lên Điện Biên, Người Lính Không Tuổi",
    },
]


def add_books():
    """Add additional books to the database."""
    logger.info("=" * 60)
    logger.info("Adding More Vietnamese Books")
    logger.info("=" * 60)

    # Add books
    logger.info(f"Adding {len(ADDITIONAL_BOOKS)} books...")
    result = ingest_books_data(ADDITIONAL_BOOKS)
    logger.info(
        f"✅ Books added: {result['books_added']} books, "
        f"{result['chunks_created']} vector chunks created"
    )
    
    if result['errors']:
        logger.warning("Errors encountered:")
        for err in result['errors']:
            logger.warning(f"  ⚠️ {err}")

    # Add authors
    logger.info(f"\nAdding {len(ADDITIONAL_AUTHORS)} author profiles...")
    authors_added = 0
    for author_data in ADDITIONAL_AUTHORS:
        try:
            # Add to database
            insert_author_sync(
                name=author_data["name"],
                bio=author_data["bio"],
                nationality=author_data.get("nationality", "Vietnamese"),
                birth_year=author_data.get("birth_year"),
                notable_works=author_data.get("notable_works", "")
            )
            
            # Add to vector store
            add_author_to_vector_store(author_data)
            authors_added += 1
            logger.info(f"  ✓ {author_data['name']}")
        except Exception as e:
            logger.warning(f"  ⚠️ Failed to add {author_data['name']}: {e}")

    logger.info(f"\n✅ Added {authors_added} author profiles")
    
    # Show final stats
    from agent.vector_store import get_collection_stats
    stats = get_collection_stats()
    
    logger.info("\n" + "=" * 60)
    logger.info("Final Statistics:")
    logger.info(f"  📚 Total books in database: {result['books_added']}")
    logger.info(f"  📊 Total vector chunks: {stats['total_chunks']}")
    logger.info(f"  ✍️ Total authors: {authors_added}")
    logger.info("=" * 60)
    logger.info("✅ Done! New books added successfully!")
    

if __name__ == "__main__":
    add_books()
