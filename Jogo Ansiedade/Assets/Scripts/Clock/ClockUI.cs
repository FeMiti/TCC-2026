using TMPro;
using UnityEngine;

public class ClockUI : MonoBehaviour
{

    [SerializeField] private TMP_Text hourText;
    [SerializeField] private TMP_Text twoDotsText;
    [SerializeField] private TMP_Text minutesText;
    [SerializeField] private TMP_Text finalText;

    public void UpdateClock()
    {
        hourText.text=ClockManager.Instance.currentHour.ToString("D2");          
        minutesText.text=ClockManager.Instance.currentMinute.ToString("D2");
    }

    public void EndClock(EndingList ending)
    {
        hourText.text="";
        minutesText.text="";
        twoDotsText.text="";
        switch (ending)
        {
            case EndingList.TasksCompleted:
                finalText.text="Todas as tarefas completas!";
                break;
            case EndingList.OutOfTime:
                finalText.text="Acabou o tempo!";
                break;
            case EndingList.PanicAttack:
                finalText.text="...";
                break;
        }
    }
}
