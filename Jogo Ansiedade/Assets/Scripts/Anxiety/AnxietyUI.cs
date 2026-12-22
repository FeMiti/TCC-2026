using TMPro;
using UnityEngine;
using UnityEngine.UI;

public class AnxietyUI : MonoBehaviour
{

    [SerializeField] private Slider slider;
    [SerializeField] private TMP_Text text;
    [SerializeField] private RawImage handleImage;
    [SerializeField] private RawImage expression;
    [SerializeField] private Image fill;

    [Header("Cabeças e Expressões")]
    [SerializeField] private Texture2D verde;
    [SerializeField] private Texture2D amarelo;
    [SerializeField] private Texture2D vermelho;
    [SerializeField] private Texture2D calmo;
    [SerializeField] private Texture2D ansioso;
    [SerializeField] private Texture2D em_panico;

    // Start is called once before the first execution of Update after the MonoBehaviour is created
    void Start()
    {
        slider.maxValue=AnxietyManager.maxAnxiety;
        slider.value=AnxietyManager.Instance.currentAnxiety;
        UpdateAnxietyBar();
    }
    
    public void UpdateAnxietyBar()
    {
        slider.value=AnxietyManager.Instance.currentAnxiety;
        text.text=AnxietyManager.Instance.currentAnxiety.ToString();

        switch (AnxietyManager.Instance.currentState)
        {
            case AnxietyState.Calm:
                handleImage.texture=verde;
                expression.texture=calmo;
                fill.color=Color.green;
                break;
            
            case AnxietyState.Anxious:
                handleImage.texture=amarelo;
                expression.texture=ansioso;
                fill.color=Color.yellow;
                break;

            case AnxietyState.Panicking:
                handleImage.texture=vermelho;
                expression.texture=em_panico;
                fill.color=Color.red;
                break;
        }
    }
}
