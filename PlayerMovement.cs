using UnityEngine;

public class PlayerMovement : MonoBehaviour
{
    // get tilesize from tile object
    private float tileSize = 1;
    private Vector2 currentPosition; // Player's current position on the grid

    public int frameInterval = 30;

    void Start()
    {
        // Initialize player's position to its starting position
        currentPosition = transform.position;
    }

    void Update()
    {
        // HandleInput();

        if (Time.frameCount % frameInterval == 0)
        {
            RandomMovement();
        }


    }
    private void HandleInput()
    {
        Vector2 newPosition = currentPosition;

        if (Input.GetKeyDown(KeyCode.W)) newPosition += Vector2.up * tileSize;
        else if (Input.GetKeyDown(KeyCode.S)) newPosition += Vector2.down * tileSize;
        else if (Input.GetKeyDown(KeyCode.A)) newPosition += Vector2.left * tileSize;
        else if (Input.GetKeyDown(KeyCode.D)) newPosition += Vector2.right * tileSize;

        // Boundary check (replace with your grid size)
        if (newPosition.x >= -4 && newPosition.x <= 4 * tileSize &&
            newPosition.y <= 4 && newPosition.y >= -4 * tileSize)
        {
            currentPosition = newPosition;
            transform.position = currentPosition;
        }

    }

    private void RandomMovement()
    {
        // Random movement
        Vector2 newPosition = currentPosition;
        int randomDirection = Random.Range(0, 4);
        if (randomDirection == 0)
        {
            newPosition += Vector2.up * tileSize;
        }
        else if (randomDirection == 1)
        {
            newPosition += Vector2.down * tileSize;
        }
        else if (randomDirection == 2)
        {
            newPosition += Vector2.left * tileSize;
        }
        else if (randomDirection == 3)
        {
            newPosition += Vector2.right * tileSize;
        }

        // Boundary check (replace with your grid size)
        if (newPosition.x >= -4 && newPosition.x <= 4 * tileSize &&
            newPosition.y <= 4 && newPosition.y >= -4 * tileSize)
        {
            currentPosition = newPosition;
            transform.position = currentPosition;
        }
    }

}
