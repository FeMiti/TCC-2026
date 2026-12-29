using System.Collections.Generic;
using TMPro;
using UnityEngine;
using UnityEngine.UI;

public class TutorialsMenu : MonoBehaviour
{
    [SerializeField] private List<MinigamesTutorials> tutorialData;
    [SerializeField] private List<Button> buttons;
    [SerializeField] private RawImage imagem;
    [SerializeField] private TMP_Text legenda;

    private int currentButton=0;

    private void Start()
    {
        UpdateButtons();
        SetTutorial();
    }

    private void UpdateButtons()
    {
        for(int i = 0; i < buttons.Count; i++)
        {
            if (currentButton == i)
            {
                buttons[i].GetComponent<RawImage>().color=new Color32(27,159,214,255);
            }
            else
            {
                buttons[i].GetComponent<RawImage>().color=Color.white;
            }
        }
    }

    private void SetTutorial()
    {
        imagem.texture=tutorialData[currentButton].imagem;
        legenda.text=tutorialData[currentButton].tutorial;
    }

    public void PressButton(int button)
    {
        currentButton=button;
        UpdateButtons();
        SetTutorial();
    }
}
