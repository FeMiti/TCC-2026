using UnityEngine;

public class OptionsMenu : MonoBehaviour
{
    [SerializeField] private GameObject optionsMenu;
    [SerializeField] private GameObject allOptions;
    [SerializeField] private GameObject generalOptions;
    [SerializeField] private GameObject audioOptions;
    [SerializeField] private GameObject controlsOptions;

    public void BackAllOptions()
    {
        generalOptions.SetActive(false);
        audioOptions.SetActive(false);
        controlsOptions.SetActive(false);
        allOptions.SetActive(true);
    }

    public void OpenGeneralOptions()
    {
        allOptions.SetActive(false);
        generalOptions.SetActive(true);
    }

    public void OpenAudioOptions()
    {
        allOptions.SetActive(false);
        audioOptions.SetActive(true);
    }

    public void OpenControlsOptions()
    {
        allOptions.SetActive(false);
        controlsOptions.SetActive(true);
    }
}
