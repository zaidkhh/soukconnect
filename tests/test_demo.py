from soukconnect import demo


def test_le_scenario_de_demonstration_s_execute(capsys):
    demo.main()
    sortie = capsys.readouterr().out
    assert "payée" in sortie
    assert "Total     : 423,80 DH" in sortie
