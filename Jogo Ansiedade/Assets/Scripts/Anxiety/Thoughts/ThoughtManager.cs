using System.Collections.Generic;
using TMPro;
using Unity.VisualScripting;
using UnityEngine;

public class ThoughtManager : MonoBehaviour
{

    public static ThoughtManager Instance;

    [SerializeField] private List<ThoughtData> thoughts;
    private ThoughtData currentThought;

    [SerializeField] private TMP_Text pensamento;

    private void Awake()
    {
        Instance=this;
    }

    public void Pensar(TaskList task, AnxietyState state, ThoughtTypes type)
    {
        bool achou=false;

        for(int i = 0; i < thoughts.Count; i++)
        {
            if(thoughts[i].task==task && thoughts[i].anxietyState==state && thoughts[i].type == type)
            {
                achou=true;
                currentThought=thoughts[i];
                break;
            }
        }

        if (!achou)
        {
            Debug.Log("Pensamento não encontrado.");
            return;
        }

        pensamento.text = currentThought.thought;
    }
}
