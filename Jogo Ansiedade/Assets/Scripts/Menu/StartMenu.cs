using TMPro;
using UnityEngine;
using UnityEngine.UI;

public class StartMenu : MonoBehaviour
{
    [SerializeField] private CanvasGroup gameUI;
    [SerializeField] private CanvasGroup minigameCanvas;

    [SerializeField] private TMP_Text carregamento;
    [SerializeField] private GameObject check;

    [SerializeField] private GameObject startMenu;

    public bool DDAiniciado=false;

    // Start is called once before the first execution of Update after the MonoBehaviour is created
    void Start()
    {
        Time.timeScale=0f;
        PauseMenu.Instance.SetCanvas(gameUI,false);
        PauseMenu.Instance.SetCanvas(minigameCanvas,false);
        Cursor.visible=true;
        Cursor.lockState=CursorLockMode.None;
        UpdateDDACarregando();
    }

    public void StartGame()
    {
        if(GameSettings.difficulty==3 && !DDAiniciado)
            return;

        Cursor.visible=false;
        Cursor.lockState=CursorLockMode.Locked;
        startMenu.SetActive(false);
        PauseMenu.Instance.SetCanvas(minigameCanvas,true);
        PauseMenu.Instance.SetCanvas(gameUI,true);
        PauseMenu.Instance.onEnding=false;
        Time.timeScale=1f;
    }

    public void UpdateDDACarregando()
    {
        if (GameSettings.difficulty != 3)
        {
            carregamento.text="DDA desligado";
            check.SetActive(false);
        }
        else if (!DDAiniciado)
        {
            carregamento.text="DDA carregando...";
            check.SetActive(false);
        }
        else
        {
            carregamento.text="DDA carregado!";
            check.SetActive(true);
        }
    }
}
