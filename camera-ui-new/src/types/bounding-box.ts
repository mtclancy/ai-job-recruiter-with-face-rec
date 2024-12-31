export interface BoxResponse {
    x: number,
    y: number,
    width: number,
    height: number
}

export interface FaceBox {
    bounding_box: [x: number, y: number, width: number, height: number];
    name: string
  }