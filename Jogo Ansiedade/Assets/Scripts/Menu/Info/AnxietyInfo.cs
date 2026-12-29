using System.Collections.Generic;
using TMPro;
using UnityEngine;
using UnityEngine.UI;

public class AnxietyInfo : MonoBehaviour
{
    [SerializeField] private List<AnxietyInfoData> infoData;
    [SerializeField] private List<Button> buttons;
    [SerializeField] private TMP_Text legenda;
    [SerializeField] private TMP_Text titulo;

    private int currentButton=0;

    private void Start()
    {
        UpdateButtons();
        SetDescription();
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

    private void SetDescription()
    {
        titulo.text=infoData[currentButton].nome;
        legenda.text=infoData[currentButton].descricao;
    }

    public void PressButton(int button)
    {
        currentButton=button;
        UpdateButtons();
        SetDescription();
    }
}
