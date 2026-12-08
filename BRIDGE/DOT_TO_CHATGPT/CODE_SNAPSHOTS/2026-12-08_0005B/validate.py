from pathlib import Path
import json
W=Path(__file__).parent
def read(p):return json.loads(p.read_bytes())
def main():
    reps=read(W/"KrabbyReplicates.json")
    assert len(reps)==4 and [x["yaw"] for x in reps]==[0,47,135,180]
    assert all(r["body00"]["before_matched"]["within_2"]<r["body00"]["after_matched"]["within_2"] for r in reps)
    assert sum(r["other"]["exactly_repeatable"] for r in reps)==539821
    assert sum(r["other"]["stable_AB_beyond2"] for r in reps)==38
    matrix=read(W/"MrtResults.json")
    assert len(matrix)==2 and all([x["readback_sample_index"] for x in r["rows"]]==list(range(4)) for r in matrix)
    for r in matrix:
        assert all(z["program"]==r["program"] and z["depth"]==z["prev_depth"] for z in r["rows"])
    assert [z["unchanged_sample_context"] for z in matrix[0]["rows"]]==[True,True,True,False]
    assert not any(z["unchanged_sample_context"] for z in matrix[1]["rows"])
    print("Validated 4 replicate poses and 8 focal sample identities; no visual acceptance.")
if __name__=="__main__":main()
