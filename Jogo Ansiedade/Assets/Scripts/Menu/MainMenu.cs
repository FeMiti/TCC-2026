using UnityEditor;
using UnityEngine;
using UnityEngine.SceneManagement;

public class MainMenu : MonoBehaviour
{
    [SerializeField] private GameObject mainMenu;
    [SerializeField] private GameObject optionsMenu;
    [SerializeField] private GameObject infoMenu;

    private void Start()
    {
        Cursor.visible=true;
        Cursor.lockState=CursorLockMode.None;
    }

    public void StartGame()
    {
        Debug.Log("Clicou Start");
        GameSettings.inGame=true;
        SceneManager.LoadScene("Game");
    }

    public void OptionsMenu()
    {
        mainMenu.SetActive(false);
        if(!GameSettings.inGame)
            MenuCamera.Instance.ChangeCamera(1);
        optionsMenu.SetActive(true);
    }

    public void InfoMenu()
    {
        mainMenu.SetActive(false);
        if(!GameSettings.inGame)
            MenuCamera.Instance.ChangeCamera(2);
        infoMenu.SetActive(true);
    }

    public void BackToMainMenu()
    {
        optionsMenu.SetActive(false);
        infoMenu.SetActive(false);
        if(!GameSettings.inGame)
            MenuCamera.Instance.ChangeCamera(0);
        mainMenu.SetActive(true);
    }

    public void QuitGame()
    {
        Debug.Log("Clicou Quit");
        Application.Quit();
    }
}
