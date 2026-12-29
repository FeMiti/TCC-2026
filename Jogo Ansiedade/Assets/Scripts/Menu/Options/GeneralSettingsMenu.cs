using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UI;

public class GeneralSettingsMenu : MonoBehaviour
{
    
    [SerializeField] private Button anxietyEffects;
    [SerializeField] private List<Button> difficulty;

    void Start()
    {
        UpdateEffectsButton();
        UpdateDifficultyButtons();
    }

    private void UpdateDifficultyButtons()
    {
        for(int i = 0; i < difficulty.Count; i++)
        {
            if (GameSettings.difficulty == i)
            {
                difficulty[i].GetComponent<RawImage>().color=new Color32(27,159,214,255);
            }
            else
            {
                difficulty[i].GetComponent<RawImage>().color=Color.white;
            }
        }
    }

    private void UpdateEffectsButton()
    {
        if (GameSettings.anxietyEffects)
        {
            anxietyEffects.GetComponent<RawImage>().color=new Color32(27,159,214,255);
        }
        else
        {
            anxietyEffects.GetComponent<RawImage>().color=Color.white;
        }
    }

    public void ChangeEffects()
    {
        if(GameSettings.inGame)
            return;
        GameSettings.anxietyEffects=!GameSettings.anxietyEffects;
        UpdateEffectsButton();
    }

    public void ChangeDifficulty(int difficulty)
    {
        if(GameSettings.inGame)
            return;
        GameSettings.difficulty=difficulty;
        UpdateDifficultyButtons();
    }
}
