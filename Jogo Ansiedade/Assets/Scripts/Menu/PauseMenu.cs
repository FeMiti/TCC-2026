using System.Collections.Generic;
using UnityEngine;
using UnityEngine.SceneManagement;

public class PauseMenu : MonoBehaviour
{
    public bool isPaused=false;
    public bool onEnding=true;

    public static PauseMenu Instance;

    [SerializeField] private CanvasGroup gameUI;
    [SerializeField] private CanvasGroup minigameCanvas;

    [SerializeField] private GameObject pauseMenu;

    [SerializeField] private List<GameObject> desativados;
    [SerializeField] private List<GameObject> ativados;

    private void Awake()
    {
        Instance=this;
    }

    // Update is called once per frame
    void Update()
    {
        if(onEnding) return;

        if (Input.GetKeyDown(KeyCode.Escape))
        {
            if (isPaused)
            {
                ResumeEsc();
                ResumeGame();
            }
            else
            {
                PauseGame();
            }
        }
    }

    private void PauseGame()
    {
        Time.timeScale=0f;
        SetCanvas(gameUI,false);
        SetCanvas(minigameCanvas,false);
        pauseMenu.SetActive(true);
        if (!MinigameManager.Instance.onMinigame)
        {  
            Cursor.visible=true;
            Cursor.lockState=CursorLockMode.None;
        }
        isPaused=true;
    }

    public void ResumeGame()
    {
        if (!MinigameManager.Instance.onMinigame)
        {
            Cursor.visible=false;
            Cursor.lockState=CursorLockMode.Locked;    
        }
        pauseMenu.SetActive(false);
        SetCanvas(minigameCanvas,true);
        SetCanvas(gameUI,true);
        Time.timeScale=1f;
        isPaused=false;
    }

    public void QuitGame()
    {
        GameSettings.inGame=false;
        SceneManager.LoadScene("Menu");
    }

    public void SetCanvas(CanvasGroup canvas, bool state)
    {
        if (state)
        {
            canvas.alpha=1f;
        }
        else
        {
            canvas.alpha=0f;
        }

        canvas.interactable=state;
        canvas.blocksRaycasts=state;
    }

    private void ResumeEsc()
    {
        for(int i = 0; i < ativados.Count; i++)
        {
            ativados[i].SetActive(true);
        }
        for(int i = 0; i < desativados.Count; i++)
        {
            desativados[i].SetActive(false);
        }
    }
}
