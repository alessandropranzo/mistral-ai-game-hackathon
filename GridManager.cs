using System;
using UnityEngine;

public class GridManager : MonoBehaviour
{
    // Start is called once before the first execution of Update after the MonoBehaviour is created
    [SerializeField]
    private int rows = 9;

    [SerializeField]
    private int columns = 9;

    [SerializeField]
    private float tileSize = 1;

    [SerializeField]
    private int appleCount = 1;

    // Sprite Renderer component of the tile prefab
    private SpriteRenderer spriteRenderer;

    // Define Array
    private GameObject[,] gridArray;


    void Start()
    {
        gridArray = new GameObject[columns, rows];
        GenerateGrid();
        SpawnApples();
    }

    // Update is called once per frame
    void Update()
    {
        // if player presses space, try to eat apple
        if (Input.GetKeyDown(KeyCode.Space))
        {
            EatApple();
        }
    }

    private void EatApple()
    {
        // get player's position
        Vector2 playerPos = GameObject.Find("Player").transform.position;

        // get the grid position of the player
        int playerX = (int)(playerPos.x / tileSize);
        int playerY = (int)(-playerPos.y / tileSize);

        // check if there is an apple at the player's position
        if (gridArray[playerX + (columns - 1) / 2, -playerY + (rows - 1) / 2] != null)
        {
            // destroy the apple
            Debug.Log("Apple Eaten");
            Destroy(gridArray[playerX + (columns - 1) / 2, -playerY + (rows - 1) / 2]);
            gridArray[playerX + (columns - 1) / 2, -playerY + (rows - 1) / 2] = null;

            // spawn a new apple
            SpawnSingleApple();
        }
    }

    private void SpawnApples()
    {
        // spawn appleCount number of apples

        for (int i = 0; i < appleCount; i++)
        {
            if (!SpawnSingleApple())
            {
                i--;
            }
        }

    }

    private Boolean SpawnSingleApple()
    {
        int lowerBoundCol = -(columns - 1) / 2;
        int upperBoundCol = (columns - 1) / 2;
        int lowerBoundRow = -(rows - 1) / 2;
        int upperBoundRow = (rows - 1) / 2;
        int randomX = UnityEngine.Random.Range(lowerBoundCol, upperBoundCol + 1);
        int randomY = UnityEngine.Random.Range(lowerBoundRow, upperBoundRow + 1);
        float posX = randomX * tileSize;
        float posY = randomY * -tileSize;

        // check if the apple is already there
        if (gridArray[randomX + (columns - 1) / 2, -randomY + (rows - 1) / 2] != null)
        {
            return false;
        }

        // check if the apple is not spawned on the player
        if (randomX == 0 && randomY == 0)
        {
            return false;
        }

        GameObject apple = (GameObject)Instantiate(Resources.Load("Apple"));
        apple.transform.position = new Vector2(posX, posY);

        spriteRenderer = apple.GetComponent<SpriteRenderer>();
        spriteRenderer.sortingOrder = 1;

        gridArray[randomX + (columns - 1) / 2, -randomY + (rows - 1) / 2] = apple;
        return true;
    }

    private void GenerateGrid()
    {
        GameObject referenceTile = (GameObject)Instantiate(Resources.Load("Tile"));
        for (int row = 0; row < rows; row++)
        {
            for (int column = 0; column < columns; column++)
            {
                GameObject tile = (GameObject)Instantiate(referenceTile, transform);
                float posX = column * tileSize;
                float posY = row * -tileSize;
                tile.transform.position = new Vector2(posX, posY);
            }
        }
        Destroy(referenceTile);

        float gridW = columns * tileSize;
        float gridH = rows * tileSize;
        transform.position = new Vector2(-gridW / 2 + tileSize / 2, gridH / 2 - tileSize / 2);;
    }
}
