using TMPro;
using UnityEngine;
using UnityEngine.SceneManagement;
using System.Text;
using System.Collections.Generic;

public class Ending : MonoBehaviour
{      
    public void RestartGame()
    {
        SceneManager.LoadSceneAsync(SceneManager.GetActiveScene().buildIndex);
    }

    public void QuitGame()
    {
        GameSettings.inGame=false;
        SceneManager.LoadScene("Menu");
    }
}
