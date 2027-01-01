using System.Collections.Generic;
using System.Linq;
using TMPro;
using UnityEngine;

public class MessageMinigame : MonoBehaviour, IMinigame
{

    private MinigameManager minigameManager;

    [SerializeField] private List<MessagesData> messages;

    [SerializeField] private MessageButtons[] buttons;

    [SerializeField] private TMP_Text questionText;

    private int correctButton;

    private MessagesData currentMessage;

    public void Setup(MinigameManager manager)
    {
        minigameManager=manager;

        int rand = Random.Range(0,manager.mensagens.Count);

        currentMessage=messages[manager.mensagens[rand]];

        manager.mensagens.RemoveAt(rand);

        questionText.text=currentMessage.question;
        currentMessage=ShuffleWrongMessages(currentMessage);

        correctButton=Random.Range(0,buttons.Length);
        ShuffleButtons();
    }

    private MessagesData ShuffleWrongMessages(MessagesData current)
    {
        for(int i=0; i < currentMessage.wrongAnswers.Count();i++)
        {
            int rand = Random.Range(i,currentMessage.wrongAnswers.Count());

            (current.wrongAnswers[i], current.wrongAnswers[rand]) = (current.wrongAnswers[rand], current.wrongAnswers[i]);
        }

        return current;
    }

    private void ShuffleButtons()
    {
        int j=0;
        for(int i=0; i < buttons.Length; i++)
        {
            if (i == correctButton)
            {
                buttons[i].Setup(currentMessage.correctAnswer, this, true);
            }

            else
            {
                buttons[i].Setup(currentMessage.wrongAnswers[j], this, false);
                j++;
            }
        }
    }

    public void RightAnswer()
    {
        FinishMinigame();
    }

    public void WrongAnswer()
    {
        int modificadorDano;
        if(DDAController.Instance.dificuldadeAtual==0)
            modificadorDano=0;
        else
            modificadorDano=5;

        AnxietyManager.Instance.IncreaseAnxiety(10+modificadorDano);
        if(AnxietyManager.Instance.currentAnxiety<100)
            ThoughtManager.Instance.Pensar(TaskList.ResponderMensagem,AnxietyManager.Instance.currentState,ThoughtTypes.Damage);
    }
    
    public void FinishMinigame()
    {
        TaskManager.Instance.CompleteTask(TaskList.ResponderMensagem);
        minigameManager.CloseMinigame();
    }
}
