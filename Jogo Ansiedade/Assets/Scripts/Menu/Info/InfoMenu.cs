using UnityEngine;

public class InfoMenu : MonoBehaviour
{
    [SerializeField] private GameObject infoMenu;
    [SerializeField] private GameObject allOptions;
    [SerializeField] private GameObject tutorialsMenu;
    [SerializeField] private GameObject anxietyMenu;

    public void BackAllOptions()
    {
        tutorialsMenu.SetActive(false);
        anxietyMenu.SetActive(false);
        allOptions.SetActive(true);
    }

    public void OpenTutorialMenu()
    {
        allOptions.SetActive(false);
        tutorialsMenu.SetActive(true);
    }

    public void OpenAnxietyMenu()
    {
        allOptions.SetActive(false);
        anxietyMenu.SetActive(true);
    }
}
