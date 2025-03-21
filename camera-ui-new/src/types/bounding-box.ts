export interface BoxResponse {
    x: number,
    y: number,
    width: number,
    height: number
}

export interface FaceBox {
    bounding_box: [x: number, y: number, width: number, height: number];
    match: boolean;
    person: {
        name: string;
        person_id: string;
        auto_generated_name: boolean;
    }

  }