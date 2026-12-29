using UnityEngine;

public class StartMenu : MonoBehaviour
{
    [SerializeField] private CanvasGroup gameUI;
    [SerializeField] private CanvasGroup minigameCanvas;

    [SerializeField] private GameObject startMenu;

    // Start is called once before the first execution of Update after the MonoBehaviour is created
    void Start()
    {
        Time.timeScale=0f;
        PauseMenu.Instance.SetCanvas(gameUI,false);
        PauseMenu.Instance.SetCanvas(minigameCanvas,false);
        Cursor.visible=true;
        Cursor.lockState=CursorLockMode.None;
    }

    public void StartGame()
    {
        Cursor.visible=false;
        Cursor.lockState=CursorLockMode.Locked;
        startMenu.SetActive(false);
        PauseMenu.Instance.SetCanvas(minigameCanvas,true);
        PauseMenu.Instance.SetCanvas(gameUI,true);
        PauseMenu.Instance.onEnding=false;
        Time.timeScale=1f;
    }
}
