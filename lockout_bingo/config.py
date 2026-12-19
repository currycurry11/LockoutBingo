"""Game configuration.

This file is intentionally simple to edit before camp. The game board is fixed
in code, while live results are written to data/game_state.json and
data/scores.json.
"""

from dataclasses import dataclass


GAME_NAME = "Lockout Bingo"
GAME_ACTIVE = True
BOARD_SIZE = 5

# Adjust these values to match the final camp rules.
FIRST_PLACE_POINTS = 100
SECOND_PLACE_POINTS = 50
BINGO_BONUS_POINTS = 100
MAX_SCORING_PLACES = 2
POSE_TASK_NUMBER = 28
POSE_PLACEMENT_POINTS = (FIRST_PLACE_POINTS, int(FIRST_PLACE_POINTS * 0.75), int(FIRST_PLACE_POINTS * 0.50), int(FIRST_PLACE_POINTS * 0.25))

# Replace these with the actual Telegram user IDs of the four team judges.
# A judge ID is assigned to exactly one team.
JUDGE_TEAM_BY_TELEGRAM_ID: dict[int, str] = {
    1321164486: "Red",
    1438717620: "Blue",
    216765641: "Green",
    239296339: "Yellow",
}

TEAM_NAMES = ("Red", "Blue", "Green", "Yellow")
TEAM_CODES = {
    "RED": "Red",
    "BLUE": "Blue",
    "GREEN": "Green",
    "YELLOW": "Yellow",
}


@dataclass(frozen=True)
class TaskDefinition:
    number: int
    name: str
    instructions: str
    judge_details: str = ""
    timer_mode: str | None = None
    timer_seconds: int | None = None
    location: str = "xxx"
    timer_increment: int | None = None

# Game numbers 11 and 13 are intentionally omitted. The centre tile is 28.
BOARD_LAYOUT = (
    (8, 18, 7, 24, 20),
    (16, 2, 19, 6, 1),
    (27, 3, 28, 21, 12),
    (5, 17, 9, 23, 14),
    (15, 4, 22, 26, 25),
)

_TASKS = (
    TaskDefinition(1, "Counting Ducks", "Count the ducks. Different duck colours have different point values.", "Answer key: record the total ducks by colour and apply the configured point values: yellow=1, blue=2, red=3. Verify the count and total.") ,
    TaskDefinition(2, "Backward Alphabet", "As a team, recite the alphabet backwards, one letter per person.\\nIf anyone makes a mistake, restart.", "Sequence: Z Y X W V U T S R Q P O N M L K J I H G F E D C B A"),
    TaskDefinition(3, "Tongue Twister Time", "Send 1 representative. Recite all the tongue twisters in 1 go without mistakes. \\nA mistake means restarting from the beginning and next player tries.", "Accept only a complete, clear recitation with no error."),
    TaskDefinition(4, "Word Race", "Given the letters A, C, E, R, T, find all 25 common English words that can be made. Each letter may be used at most once in a word. Do not use obscure words.", "Word Race answer key — 2 letters: AT. 3 letters: ACT, ARC, ARE, ART, ATE, CAR, CAT, EAR, EAT, ERA, RAT, TAR, TEA. 4 letters: ACRE, CARE, CART, RACE, RATE, TARE, TEAR. 5 letters: CARET, CATER, CRATE, REACT, TRACE. Total: 25 accepted words."),
    TaskDefinition(5, "Silent Line-Up", "Without speaking, complete all three categories and line up in the correct order. No verbal communication is allowed while arranging yourselves.", "Use these three categories: number of siblings (fewest to most), shoe size (smallest to largest), and distance travelled to the event (shortest to longest). Verify the final ordering for each category. If there is a tie, tied players may stand together or use a pre-agreed tie-breaker without speaking."),
    TaskDefinition(6, "Moving M&Ms", "Move all M&Ms from one bowl to another using straws.", "Completion: all M&Ms are in the destination bowl. Safety: do not share straws.", "countdown", 300),
    TaskDefinition(7, "Rubberband Rifle", "Shoot rubberbands at cups and knock down 20 cups.", "Target: 20 cups. Confirm all 20 are knocked down on the floor. Safety reminder: aim only at the cups; never at people."),
    TaskDefinition(8, "Land the Paper Plane", "Fold paper planes and land 3 into the bucket.", "3 in bucket, ensure if planes fly out of compound are picked up."),
    TaskDefinition(9, "Rhyme Chain", "Take turns saying unique rhyming words until you reach 15. No hesitation or repeats.", "Starting word: light. Accepted answers must rhyme with the starting word, be unique, and be given without hesitation. Record accepted/rejected answers."),
    TaskDefinition(12, "Where’s Waldo?", "Find Waldo in all five images.", "Show the five image references and verify the correct Waldo location in each image."),
    TaskDefinition(14, "Bottle Flip", "Complete 10 successful bottle flips.", "Target: 10 successful flips. A bottle must land upright and stable."),
    TaskDefinition(15, "Frozen T-Shirt", "Team-versus-team: two T-shirts are frozen. Each player gets 30 seconds to defrost one, then returns to the back of the line.\\nFirst team to put it on wins.", "Safety: stop if anyone is cold, numb, or uncomfortable. Confirm the winner is the first team to put on its T-shirt.", "interval", 30),
    TaskDefinition(16, "Beach Game", "Search the designated sandpit and find 10 objects. Each player gets 30 seconds in the pit.", "Target: 10 specified objects. Check each object and reset the interval between players.", "interval", 30),
    TaskDefinition(17, "Connect 4", "Team-versus-team Connect 4. Each team sends one person at a time.", "Confirm the board was reset and turns were followed."),
    TaskDefinition(18, "AI Story Prompt", "Take turns saying one word to form one mostly grammatical, logical story. Include a **police officer**, a **princess**, **taking the MRT**, a **noble sacrifice**, and a **happy ending**. Respond in about 3 seconds after each person; the judge may roll back an unacceptable word.", "Required criteria: police officer; princess; taking the MRT; noble sacrifice; happy ending. Mark each criterion as it is fulfilled. The team wins only when all five are complete."),
    TaskDefinition(19, "Celebrity Interview", "The leader secretly selects a character. Ask up to 12 yes/no questions to identify them. 5 rounds", "Character pool: Bible — Noah, Moses, David, Goliath, Jonah, Samson, Daniel, Esther. Disney/Pixar — Elsa, Simba, Woody, Nemo, Buzz Lightyear, Moana, Aladdin, Mulan. Superheroes — Spider-Man, Batman, Superman, Iron Man, Thor, Hulk, Wonder Woman. Animated — SpongeBob, Shrek, Tom, Jerry, Scooby-Doo, Pikachu, Minions. Movie/TV — Harry Potter, Wednesday Addams, Sherlock Holmes, Mr Bean, Jack Sparrow. Track 12 questions."),
    TaskDefinition(20, "The Worst Sandwich", "Two groups make the worst sandwich possible within 2 minutes.\\nThe 2 taskmasters decide unanimously which sandwhich is worse", "but... the winning team must finish it; otherwise the other team may steal the point by finishing it. Record taste-test result and whether the point was won or stolen.", "countdown", 120),
    TaskDefinition(21, "Count to 13", "Count to 13 as a group, taking turns. Odd numbers require a squat; even numbers require a jump.\\nIf you make a mistake, restart.", "Rounds: 1) squat odd, jump even; 2) add salute on multiples of 3; 3) mispronounce multiples of 4; 4) spin when saying any number containing the letter T (2, 3, 8, 10, 12). Rules are cummulative; ie last round has all the rules"),
    TaskDefinition(22, "Don’t Say It!", "For five selected categories, name eight different answers without saying the youth leader’s secret favourite. On failure, restart and do not reuse any previous answers.", "Choose five categories from: vegetable, fruit, drink, fast-food item, ice-cream flavour, colour, animal, Bible book, school subject, dessert. Enter the secret forbidden answer for each selected category and track previous answers."),
    TaskDefinition(23, "Do the Wrong Thing", "“Do the opposite of the following: you must under no circumstance not avoid not making the bell not ring. The task is over when you either hit the triangle or not hit the triangle and said, ‘i did the right thing’ 3 times. To win, do the wrong thing.“\\n(You only have 1 try)", "Verify hit the triangle did not ring and the exact phrase was said three times. One attempt only."),
    TaskDefinition(24, "Naming Chain", "You will be given a category. Each answer starts with the last letter of the previous answer. Each player has 7 seconds. If the team fails, restart, and only the first starting word must change.", "Categories: food, MRT stations, Bible names, animals, or countries/cities. Ensure all words are correct. Reset the 7-second interval for each player.", "interval", 7),
    TaskDefinition(25, "Count Macaroni", "Send 1 representative to count the macaroni. The representative starts with 10 seconds. The time increases by another 10 seconds for every multiplication question answered correctly.\\nIf time runs out, the attempt fails and the next representative takes a turn.", "There are 200 macaroni pieces. Ask multiplication questions from the prepared list below. Add 10 seconds when answer is correct. Questions:\\n1) 5 x 6 = 30\\n2) 7 x 8 = 56\\n3) 9 x 4 = 36\\n4) 12 x 3 = 36\\n5) 11 x 7 = 77\\n6) 6 x 9 = 54\\n7) 8 x 8 = 64\\n8) 4 x 12 = 48\\n9) 10 x 11 = 110\\n10) 7 x 6 = 42\\n11) 9 x 9 = 81\\n12) 3 x 11 = 33\\n13) 12 x 5 = 60\\n14) 8 x 7 = 56\\n15) 6 x 12 = 72\\n16) 4 x 9 = 36\\n17) 11 x 4 = 44\\n18) 7 x 12 = 84\\n19) 5 x 11 = 55\\n20) 9 x 6 = 54.", "countdown", 10, "xxx", 10),
    TaskDefinition(26, "Stand Up!", "Send 1 representative, they must stand after exactly 30 seconds. The stopwatch result must be 30.xxx seconds.\\nIf a player fails, the next player tries.", "Accept only 30.000–30.999 seconds; reset between players.", "stopwatch"),
    TaskDefinition(27, "Arrange the Objects", "Arrange these objects in the correct order", "Answer order: 1 wonton, 2 toothbrush, 3 tree branch, 4 fork, 5 five-dollar note, 6 six-sided die."),
    TaskDefinition(28, "Pose!", "Choose your best pose! Come up with your own or choose from [here](https://drive.google.com/file/d/19h_Ymmnou-yTGtERajnR6UST45fqFrlc/view?usp=sharing). If your taskmaster is satisfied, you win.", "Psych! hold the pose for 3 mins and not move. Start the 3-minute timer; this is is always available. use this game to take a video and pictures!", "countdown", 180),
)

_ANYWHERE = {2, 3, 4, 5, 9, 12, 19, 24, 26}
TASKS = tuple(
    TaskDefinition(t.number, t.name, t.instructions, t.judge_details, t.timer_mode, t.timer_seconds, "anywhere" if t.number in _ANYWHERE else "xxx", t.timer_increment)
    for t in _TASKS
)

if len(TASKS) != BOARD_SIZE * BOARD_SIZE:
    raise ValueError("TASKS must contain exactly 25 tasks for a 5x5 board.")

