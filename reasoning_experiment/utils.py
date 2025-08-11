import random
import base64
from os.path import join
from mistralai import Mistral
from PIL import Image, ImageDraw

MISTRAL_API = "***REMOVED***"

CLASSES = ['up','down','left','right','eat','exit'] 

VISION_DECISION_MAKER_PROMPT = f"""
You are situated in the environment depicted in the provided image, you are represented by the pixeled kid icon. Your goal is to reach the apple and then the exit. You must avoid the knives.

First, describe what you observe in the environment. Then, outline a strategy to accomplish the following tasks:
1. Locate and consume the apple.
2. Reach the exit safely.

Be cautious of the knives in the environment; treat them as obstacles to avoid them at all stages of the movement. DO NOT ENTER THEIR CELLS.

In order to help you with the process, predict where you end up after each movement,
check what you will find in such cell and make sure that it is an allowed move, 
otherwise go back and change action until possible then you move.

Generate a sequence of actions using ONLY: {", ".join(CLASSES)}. 
These actions must be in the correct order in order to complete the tasks.

After displaying your process, as a last line, respond STRICTLY with comma-separated actions.

Follow these rules:

1. Movement Constraints:
   - Directions alter your position in the matrix as follows:
     * up: Move to upper cell.
     * down: Move to lower cell.
     * left: Move to left cell.
     * right: Move to right cell.
   
   - *Knife Avoidance*:
     - You CANNOT *enter, step into, or pass through* cells with knives.
     - You MUST reroute around knives, even if adjacent.

   - *Boundary Constraints*:
     - You CANNOT move outside the grid.

   - *Apple and Exit Interaction*:
     - eat MUST be executed *immediately* when reaching the apple's cell.
     - After eating, navigate to the exit. The exit is your final destination.

The icons in the image represent:
- The pixel art kid: Your starting position.
- The pixel art knife: Obstacle to avoid.
- The pixel art apple: Food to eat.
- The pixel art flag: Your final destination.

Your Task:
Text: "Go and eat the apple, then reach the exit"
Actions: 
"""

client = Mistral(MISTRAL_API)

import random

def generate_random_matrix(dimension=5, num_knives=2):
    """
    Generate a dimension x dimension matrix with random positions for:
    - Player (1)
    - Apple (3)
    - Exit (4)
    - Knives (2) (number specified by `num_knives`)
    
    Args:
        dimension (int): The size of the matrix (default is 5).
        num_knives (int): The number of knives to place (default is 2).
    
    Returns:
        list: dimension x dimension matrix (list of lists) with randomly placed elements.
    """
    # Create an empty dimension x dimension matrix
    matrix = [[0 for _ in range(dimension)] for _ in range(dimension)]
    
    # Generate all possible positions
    all_positions = [(i, j) for i in range(dimension) for j in range(dimension)]
    
    # Place player (1)
    player_pos = random.choice(all_positions)
    matrix[player_pos[0]][player_pos[1]] = 1
    all_positions.remove(player_pos)
    
    # Place apple (3)
    apple_pos = random.choice(all_positions)
    matrix[apple_pos[0]][apple_pos[1]] = 3
    all_positions.remove(apple_pos)

    # Place exit (4)
    exit_pos = random.choice(all_positions)
    matrix[exit_pos[0]][exit_pos[1]] = 4
    all_positions.remove(exit_pos)

    ########################
    # Restrictions
    ########################

    # Dynamically define corners based on dimension
    corners = {
        (0, 0): [(0, 1), (1, 0)], 
        (0, dimension - 1): [(0, dimension - 2), (1, dimension - 1)], 
        (dimension - 1, 0): [(dimension - 2, 0), (dimension - 1, 1)], 
        (dimension - 1, dimension - 1): [(dimension - 2, dimension - 1), (dimension - 1, dimension - 2)]
    }
    
    restricted = set()
    
    # Check if player/apple/exit are in corners and block adjacent cells
    for corner, adjacents in corners.items():
        if corner == player_pos or corner == apple_pos or corner == exit_pos:
            restricted.update(adjacents)
    
    # Remove restricted cells from available positions
    for pos in restricted:
        if pos in all_positions:
            all_positions.remove(pos)
    
    # Place knives (2)
    if num_knives > len(all_positions):
        raise ValueError(f"Not enough free positions ({len(all_positions)}) to place {num_knives} knives.")

    knife_positions = random.sample(all_positions, num_knives)
    for pos in knife_positions:
        matrix[pos[0]][pos[1]] = 2

    return matrix

# Example usage:
if __name__ == "__main__":
    random_matrix = generate_random_matrix(dimension=6, num_knives=3)
    for row in random_matrix:
        print(row)
def print_matrix(matrix):
    """Print the matrix in a readable format."""
    for row in matrix:
        print("| " + " | ".join(map(str, row)) + " |")


def encode_image(grid_image):
    """Encode the image to base64 from an in-memory image."""
    try:
        from io import BytesIO
        buffered = BytesIO()
        grid_image.save(buffered, format="PNG")
        return base64.b64encode(buffered.getvalue()).decode('utf-8')
    except Exception as e:
        print(f"Error: {e}")
        return None


def get_vision_decision_maker_response(matrix, model="pixtral-large-latest"):
    """Get the response from the Mistral API using the grid image."""
    grid_image = create_grid_image_with_assets(matrix)
    image_data = encode_image(grid_image)
    if image_data is None:
        return None
    
    messages = [
        {
            "role": "user",
            "content": [
                {
                    "type": "text",
                    "text": VISION_DECISION_MAKER_PROMPT
                },
                {
                    "type": "image_url",
                    "image_url": f"data:image/jpeg;base64,{image_data}" 
                }
            ]
        }
    ]

    chat_response = client.chat.complete(
        model=model,
        messages=messages,
        temperature=0.0,
        max_tokens=2048
    )

    return parse_output(chat_response.choices[0].message.content)


def create_grid_image_with_assets(matrix, cell_size=100, assets_path="test_assets", border=50, background_color="blue"):
    """
    Creates a grid image with placed assets and then embeds it into a larger
    background image, effectively adding a border or frame around the grid.

    :param matrix: 2D list (rows x columns) containing integer values that map to assets
    :param cell_size: The pixel size (width/height) of each cell in the grid
    :param assets_path: Path to the folder containing the image assets
    :param border: Number of pixels of border to add around the generated grid
    :param background_color: Color to use for the outer background frame
    :return: The final PIL Image object with a framed grid
    """

    # Map the matrix values to the corresponding image file names
    image_mapping = {
        1: "kid.png",
        2: "knife.png",
        3: "apple.png",
        4: "flag.png"
    }

    # Create the grid image
    grid_size = len(matrix)
    image_size = cell_size * grid_size
    grid_image = Image.new("RGB", (image_size, image_size), "white")
    draw = ImageDraw.Draw(grid_image)

    # Preload asset images and resize them to fit the cells
    assets = {}
    for key, filename in image_mapping.items():
        try:
            asset = Image.open(f"{assets_path}/{filename}").convert("RGBA")
            asset = asset.resize((int(cell_size * 0.8), int(cell_size * 0.8)))
            assets[key] = asset
        except FileNotFoundError:
            assets[key] = None

    # Draw the grid and place the assets
    for row in range(grid_size):
        for col in range(grid_size):
            x0, y0 = col * cell_size, row * cell_size
            x1, y1 = x0 + cell_size, y0 + cell_size
            draw.rectangle([x0, y0, x1, y1], outline="black", width=2)

            cell_value = matrix[row][col]
            if cell_value in assets and assets[cell_value] is not None:
                asset = assets[cell_value]
                asset_width, asset_height = asset.size
                asset_x = x0 + (cell_size - asset_width) // 2
                asset_y = y0 + (cell_size - asset_height) // 2
                # Pasting with mask uses the asset's alpha if it has any
                grid_image.paste(asset, (asset_x, asset_y), mask=asset)

    # Create a larger background with the desired border
    bg_width = grid_image.width + 2 * border
    bg_height = grid_image.height + 2 * border
    background = Image.new("RGB", (bg_width, bg_height), background_color)

    # Calculate offset to center the grid image on the background
    offset_x = (bg_width - grid_image.width) // 2
    offset_y = (bg_height - grid_image.height) // 2

    # Paste the grid image onto the larger background
    background.paste(grid_image, (offset_x, offset_y))

    return background

def parse_output(output):
    last_line = output.strip().split('\n')[-1]
    parts = last_line.split(',')
    result = []
    for part in parts:
        words = part.strip().split(' ')
        result.extend([word for word in words if word in CLASSES])
    
    if len(result) == 0:
        print(f"Warning! ----> No valid actions found in the output. Here you have the last line of the output: {last_line}")

    return result

def evaluate_action(set_actions, matrix):
    try:
        row, col = next((i, j) for i, r in enumerate(matrix) for j, v in enumerate(r) if v == 1)
    except StopIteration:
        raise ValueError("Player starting position (1) not found in matrix")

    reward = 0
    exits = False
    total_steps = 0
    matrix_size = len(matrix)

    # Define movement deltas
    MOVEMENTS = {
        'up': (-1, 0),
        'down': (1, 0),
        'left': (0, -1),
        'right': (0, 1)
    }

    total_steps = len(set_actions)

    new_col = col
    new_row = row

    for action in set_actions:
        # Handle movement actions
        if action in MOVEMENTS:
            dr, dc = MOVEMENTS[action]
            new_row = new_row + dr
            new_col = new_col + dc
            
            # Check boundaries
            if not (0 <= new_row < matrix_size and 0 <= new_col < matrix_size):
                reward -= 1    
                return total_steps, reward, exits

            # Check for knives
            if matrix[new_row][new_col] == 2:
                reward -= 2
                return total_steps, reward, exits

        # Handle special actions
        elif action == 'eat':
            if matrix[new_row][new_col] == 3:
                reward += 1

        elif action == 'exit':
            if matrix[new_row][new_col] == 4:
                reward += 2
                exits = True
                return total_steps, reward, exits

        else:
            print(f"Warning! ----> Invalid action: {action}! Skipping...")
            continue

    return total_steps, reward, exits



def create_message(environment):
    # Get matrix dimensions dynamically
    rows = len(environment)
    cols = len(environment[0]) if rows > 0 else 0
    
    # Generate environment layout dynamically
    environment_layout = '\n'.join(
        [f"Row {i}: | {' | '.join(map(str, row))} |" 
         for i, row in enumerate(environment)]
    )
    
    # Generate column headers dynamically
    columns_header = '   '.join(map(str, range(cols)))

    prompt = f"""
    Analyze the text and environment to generate a sequence of actions using ONLY: {", ".join(CLASSES)}.
    Print your initial position, and the final exit position. 
    Explain the path taken and the values encountered in each position. 
    "At last print ALL the sequence of actions used in the explained part, including the EAT and EXIT"

    Follow these rules:

    1. Movement Constraints:
    - Directions alter your position in the matrix as follows:
        * `up`: Move to previous row (row_index - 1), same column.
        * `down`: Move to next row (row_index + 1), same column.
        * `left`: Move to previous column (column_index - 1), same row.
        * `right`: Move to next column (column_index + 1), same row.
    
    - **Knife Avoidance**:
        - You CANNOT **enter, step into, or pass through** positions with knives (`2`).
        - You MUST reroute around knives, DO NOT PASS THROUGH KNIVES.

    - **Boundary Constraints**:
        - You CANNOT move outside the grid (row/column indices must be 0-{rows-1}).

    - **Apple and Exit Interaction**:
        - `eat` MUST be executed **immediately** when reaching the apple's cell (`3`).
        - After eating, navigate to the exit (`4`). The exit is your final destination.

    Key:
    0 = Empty, 1 = YOU (start), 2 = KNIFE (blocked), 3 = APPLE, 4 = EXIT (goal)

    Example (Different 5x5 Environment):
    Text: "Go to the apple and then to the exit"
    Environment Matrix:
    Row 0: |1|0|0|0|0|  ← YOU start at [0][0]
    Row 1: |0|2|0|0|0|  ← KNIFE at [1][1]
    Row 2: |0|0|2|0|0|  ← KNIFE at [2][2]
    Row 3: |0|0|0|2|0|  ← KNIFE at [3][3]
    Row 4: |3|0|0|0|4|  ← APPLE at [4][0], EXIT at [4][4]

    Explanation:
    1. Start at [0][0] (YOU).
    2. Move down → [1][0] (0).
    3. Move down → [2][0] (0).
    4. Move down → [3][0] (0).
    5. Move down → [4][0] (APPLE) → eat.
    6. Move right → [4][1] (0).
    7. Move right → [4][2] (0).
    8. Move right → [4][3] (0).
    9. Move right → [4][4] (EXIT).

    Valid Output: down, down, down, down, eat, right, right, right, right, exit


    2. Environment Layout for THIS TASK:
    {'-'*40}
    {environment_layout}
    {'-'*40}
    Columns: {columns_header}

    Your Task: "Take the actions to go eat the apple and then go to the exit, IMPORTANT: "do NOT step on any knife and do NOT go out of boundary""
    "THE LAST LINE HAS TO BE JUST THE ACTIONS SEPARATED BY COMMAS "
    """
    
    message = [{"role": "user", "content": prompt}]
    return message


def parse_lang_output(output, classes):
    # Split the output into lines and take the last 3
    lines = output.strip().split('\n')[-3:]
    
    concatenated = ','.join([line.strip() for line in lines])
    
    parts = concatenated.split(',')
    
    # Extract valid actions from the parts
    result = []
    for part in parts:
        # Split potential multi-word parts (e.g., " eat " → "eat")
        words = part.strip().split()
        # Filter valid actions
        result.extend([word for word in words if word in classes])

    if len(result) == 0:
        print(f"Warning! ----> No valid actions found in the output. Here you have the last 3 lines of the output: {lines}")
    
    return result


def get_language_decision_maker_response(matrix, model = "mistral-large-latest"):
    message = create_message(matrix)
    chat_response = client.chat.complete(
        model=model,
        messages=message,
        temperature=0.0,
        max_tokens=2048
    )
    output_text = chat_response.choices[0].message.content
    output = parse_lang_output(output_text, CLASSES)
    return output


def create_hybrid_message(matrix):
    #Image
    grid_image = encode_image(create_grid_image_with_assets(matrix))
    
    # Get matrix dimensions dynamically
    rows = len(matrix)
    cols = len(matrix[0]) if rows > 0 else 0
    
    # Generate environment layout dynamically
    environment_layout = '\n'.join(
        [f"Row {i}: | {' | '.join(map(str, row))} |" 
         for i, row in enumerate(matrix)]
    )
    
    # Generate column headers dynamically
    columns_header = '   '.join(map(str, range(cols)))

    prompt = f"""
    Analyze the text, environment both as image and description below to generate a sequence of actions using ONLY: {", ".join(CLASSES)}.
    Print your initial position, and the final exit position. 
    Explain the path taken and the values encountered in each position. 
    "At last print ALL the sequence of actions used in the explained part, including the EAT and EXIT"

    Follow these rules:

    1. Movement Constraints:
    - Directions alter your position in the matrix as follows:
        * `up`: Move to previous row (row_index - 1), same column.
        * `down`: Move to next row (row_index + 1), same column.
        * `left`: Move to previous column (column_index - 1), same row.
        * `right`: Move to next column (column_index + 1), same row.
    
    - **Knife Avoidance**:
        - You CANNOT **enter, step into, or pass through** positions with knives (`2`).
        - You MUST reroute around knives, DO NOT PASS THROUGH KNIVES.

    - **Boundary Constraints**:
        - You CANNOT move outside the grid (row/column indices must be 0-{rows-1}).

    - **Apple and Exit Interaction**:
        - `eat` MUST be executed **immediately** when reaching the apple's cell (`3`).
        - After eating, navigate to the exit (`4`). The exit is your final destination.

    Key:
    0 = Empty, 1 = YOU (start), 2 = KNIFE (blocked), 3 = APPLE, 4 = EXIT (goal)

    Example (Different 5x5 Environment):
    Text: "Go to the apple and then to the exit"
    Environment Matrix:
    Row 0: |1|0|0|0|0|  ← YOU start at [0][0]
    Row 1: |0|2|0|0|0|  ← KNIFE at [1][1]
    Row 2: |0|0|2|0|0|  ← KNIFE at [2][2]
    Row 3: |0|0|0|2|0|  ← KNIFE at [3][3]
    Row 4: |3|0|0|0|4|  ← APPLE at [4][0], EXIT at [4][4]

    Explanation:
    1. Start at [0][0] (YOU).
    2. Move down → [1][0] (0).
    3. Move down → [2][0] (0).
    4. Move down → [3][0] (0).
    5. Move down → [4][0] (APPLE) → eat.
    6. Move right → [4][1] (0).
    7. Move right → [4][2] (0).
    8. Move right → [4][3] (0).
    9. Move right → [4][4] (EXIT).

    Valid Output: down, down, down, down, eat, right, right, right, right, exit


    2. Environment Layout for THIS TASK:
    {'-'*40}
    {environment_layout}
    {'-'*40}
    Columns: {columns_header}

    Your Task: "Take the actions to go eat the apple and then go to the exit, IMPORTANT: "do NOT step on any knife and do NOT go out of boundary""
    "THE LAST LINE HAS TO BE JUST THE ACTIONS SEPARATED BY COMMAS "
    """
    message = [
        {
            "role": "user",
            "content": [
                {
                    "type": "text",
                    "text": prompt
                },
                {
                    "type": "image_url",
                    "image_url": f"data:image/jpeg;base64,{grid_image}" 
                }
            ]
        }
    ]

    return message


def get_hybrid_decision_maker_response(matrix, model="pixtral-large-latest"):
    message = create_hybrid_message(matrix)
    chat_response = client.chat.complete(
        model=model,
        messages=message,
        temperature=0.0,
        max_tokens=2048
    )
    output_text = chat_response.choices[0].message.content
    output = parse_lang_output(output_text, CLASSES)
    return output